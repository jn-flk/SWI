from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Performance, Play, Reservation
from .services import create_reservation
from .tests import ReservationFixture


class FrontendTests(ReservationFixture, TestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.user)
        self.seats_url = reverse("seat_selection", args=[self.performance.pk])

    def select(self, *seats):
        return self.client.post(self.seats_url, {"seats": [seat.pk for seat in seats]})

    def url(self, name, reservation):
        return reverse(name, args=[reservation.pk])

    def test_list_shows_plays_with_upcoming_dates_in_shared_layout(self):
        past_play = Play.objects.create(title="Minulá hra", duration=timedelta(hours=1))
        for play, days in ((past_play, -1), (self.play, -1), (self.play, 5)):
            Performance.objects.create(
                hall=self.hall, play=play, start_at=self.now + timedelta(days=days)
            )
        response = self.client.get(reverse("play_list"))
        for template in ("base.html", "components/header.html", "components/footer.html"):
            self.assertTemplateUsed(response, template)
        self.assertEqual(list(response.context["plays"]), [self.play])
        self.assertContains(response, "2 termíny")
        self.assertNotContains(response, "Minulá hra")

    def test_play_detail_lists_dates_with_free_seats(self):
        self.create(2)
        self.seats[2].is_active = False
        self.seats[2].save()
        response = self.client.get(reverse("play_detail", args=[self.play.pk]))
        self.assertEqual(list(response.context["dates"]), [self.performance])
        self.assertContains(response, "17 volných míst")
        self.assertContains(response, self.seats_url)

    def test_reservation_step_shows_progress_and_hold_countdown(self):
        reservation = self.create(1)
        response = self.client.get(self.url("reservation_form", reservation))
        self.assertContains(response, 'aria-current="step">Údaje')
        self.assertContains(
            response, f'data-hold-until="{int(reservation.hold_until.timestamp())}"'
        )
        self.assertContains(response, "hold__icon")

    def test_seat_selection_requires_login(self):
        self.client.logout()
        response = self.client.get(self.seats_url)
        self.assertRedirects(response, f"{reverse('login')}?next={self.seats_url}")

    def test_blocked_and_inactive_seats_are_shown_unavailable(self):
        create_reservation(self.other_user, self.performance.pk, [self.seats[0].pk])
        self.seats[1].is_active = False
        self.seats[1].save()
        response = self.client.get(self.seats_url)
        available = {
            item["seat"].pk: item["available"]
            for _, seats in response.context["rows"] for item in seats
        }
        self.assertFalse(available[self.seats[0].pk])
        self.assertFalse(available[self.seats[1].pk])
        self.assertTrue(available[self.seats[2].pk])

    def test_expired_hold_is_released_when_seat_selection_opens(self):
        reservation = create_reservation(
            self.user, self.performance.pk, [self.seats[0].pk],
            now=timezone.now() - timedelta(minutes=16),
        )
        response = self.client.get(self.seats_url)
        available = {
            item["seat"].pk: item["available"]
            for _, seats in response.context["rows"] for item in seats
        }
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.EXPIRED)
        self.assertTrue(available[self.seats[0].pk])

    def test_returning_to_seat_selection_releases_own_active_hold(self):
        reservation = self.create(1)
        self.client.get(self.seats_url)
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.CANCELLED)
        self.assertFalse(reservation.allocations.get().active)

    def test_returning_to_seat_selection_keeps_other_users_hold(self):
        reservation = create_reservation(
            self.other_user, self.performance.pk, [self.seats[0].pk],
        )
        response = self.client.get(self.seats_url)
        available = {
            item["seat"].pk: item["available"]
            for _, seats in response.context["rows"] for item in seats
        }
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.DRAFT)
        self.assertFalse(available[self.seats[0].pk])

    def test_unavailable_seat_cannot_be_reserved(self):
        self.create(1)
        response = self.select(self.seats[0])
        self.assertFormError(
            response.context["form"], "seats", "Vybrané sedadlo už není dostupné."
        )
        self.assertEqual(Reservation.objects.count(), 1)

    def test_service_error_is_shown_in_form(self):
        self.performance.start_at = timezone.now() + timedelta(minutes=10)
        self.performance.save()
        response = self.select(self.seats[0])
        self.assertFormError(
            response.context["form"], None, "Rezervace nelze přijmout 15 minut před začátkem."
        )
        self.assertEqual(Reservation.objects.count(), 0)

    def test_full_flow_confirms_reservation(self):
        response = self.select(self.seats[0], self.seats[1])
        reservation = Reservation.objects.get()
        self.assertRedirects(response, self.url("reservation_form", reservation))

        response = self.client.post(self.url("reservation_form", reservation), {
            "first_name": "Jan", "last_name": "Novák", "email": "jan@example.com",
        })
        summary_url = self.url("reservation_summary", reservation)
        self.assertRedirects(response, summary_url)
        self.assertContains(self.client.get(summary_url), "Jan Novák")

        response = self.client.post(summary_url)
        self.assertRedirects(response, self.url("reservation_success", reservation))
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.CONFIRMED)
        self.assertEqual(reservation.seats.count(), 2)

    def test_invalid_contact_form_shows_errors_and_keeps_draft(self):
        reservation = self.create(1)
        response = self.client.post(self.url("reservation_form", reservation), {
            "first_name": "", "last_name": "Novák", "email": "neplatny",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.context["form"].errors), {"first_name", "email"})
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.DRAFT)

    def test_submitting_contact_details_keeps_fixed_hold(self):
        reservation = create_reservation(
            self.user, self.performance.pk, [self.seats[0].pk],
            now=timezone.now() - timedelta(
                seconds=max(1, settings.RESERVATION_HOLD_MINUTES * 60 // 2)
            ),
        )
        hold_until = reservation.hold_until
        self.client.post(self.url("reservation_form", reservation), {
            "first_name": "Jan", "last_name": "Novák", "email": "jan@example.com",
        })
        reservation.refresh_from_db()
        self.assertEqual(reservation.hold_until, hold_until)

    def test_expired_hold_cannot_be_confirmed(self):
        reservation = create_reservation(
            self.user, self.performance.pk, [self.seats[0].pk],
            now=timezone.now() - timedelta(minutes=16),
        )
        response = self.client.post(self.url("reservation_summary", reservation))
        self.assertRedirects(response, self.seats_url)
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.EXPIRED)

    def test_other_users_reservation_is_not_found(self):
        reservation = self.create(1)
        self.client.force_login(self.other_user)
        for name in ("reservation_form", "reservation_summary", "reservation_success"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(self.url(name, reservation)).status_code, 404)


class RegistrationTests(TestCase):
    url = reverse("register")
    password = "Divadlo-2026-heslo"

    def register(self, **data):
        return self.client.post(self.url, {
            "username": "novak", "password1": self.password, "password2": self.password, **data,
        })

    def test_registration_creates_user_logs_in_and_follows_next(self):
        response = self.register(next="/performances/1/seats/")
        self.assertRedirects(response, "/performances/1/seats/", fetch_redirect_response=False)
        user = get_user_model().objects.get(username="novak")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_invalid_registration_shows_errors_without_creating_user(self):
        response = self.register(password2="jine-heslo")
        self.assertEqual(response.status_code, 200)
        self.assertIn("password2", response.context["form"].errors)
        self.assertFalse(get_user_model().objects.exists())

    def test_external_next_is_ignored(self):
        response = self.register(next="https://example.com/")
        self.assertRedirects(response, reverse("play_list"))


class ResumeDraftFrontendTests(ReservationFixture, TestCase):
    """Navbar resume button, replacement notice and release message (AC-10 to AC-12)."""

    def setUp(self):
        super().setUp()
        self.client.force_login(self.user)
        self.later_performance = Performance.objects.create(
            hall=self.hall, play=self.play, start_at=self.now + timedelta(days=5)
        )
        self.later_seats_url = reverse("seat_selection", args=[self.later_performance.pk])

    def draft(self):
        return create_reservation(self.user, self.performance.pk, [self.seats[0].pk])

    def test_navbar_shows_timer_and_resume_button_on_other_pages(self):
        draft = self.draft()
        form_url = reverse("reservation_form", args=[draft.pk])
        for url in (reverse("play_list"), reverse("play_detail", args=[self.play.pk])):
            response = self.client.get(url)
            self.assertContains(response, f'data-hold-until="{int(draft.hold_until.timestamp())}"')
            self.assertContains(response, 'data-on-expiry="hide"')
            self.assertContains(response, f'href="{form_url}"')
            self.assertContains(response, "Zpět k rezervaci")
            self.assertContains(response, "js/hold_countdown.js")

    def test_reservation_steps_show_timer_without_resume_button(self):
        draft = self.draft()
        for name in ("reservation_form", "reservation_summary"):
            response = self.client.get(reverse(name, args=[draft.pk]))
            self.assertContains(response, 'data-on-expiry="redirect"')
            self.assertNotContains(response, "Zpět k rezervaci")

    def test_navbar_is_empty_without_active_draft(self):
        response = self.client.get(reverse("play_list"))
        self.assertNotContains(response, "Zpět k rezervaci")
        self.assertNotContains(response, "data-hold-until")
        self.assertNotContains(response, "js/hold_countdown.js")

    def test_resume_button_leads_back_to_the_draft(self):
        draft = self.draft()
        response = self.client.get(reverse("reservation_form", args=[draft.pk]))
        self.assertEqual(response.status_code, 200)
        draft.refresh_from_db()
        self.assertEqual(draft.status, Reservation.Status.DRAFT)

    def test_other_performance_shows_replacement_notice_and_keeps_draft(self):
        draft = self.draft()
        response = self.client.get(self.later_seats_url)
        self.assertContains(response, "Máte rozpracovanou rezervaci na")
        self.assertContains(response, 'name="replace_draft" value="1"')
        self.assertContains(response, "Zrušit předchozí výběr a pokračovat")
        self.assertContains(response, "Zpět k rezervaci")
        draft.refresh_from_db()
        self.assertEqual(draft.status, Reservation.Status.DRAFT)

    def test_confirmed_replacement_cancels_previous_draft(self):
        draft = self.draft()
        response = self.client.post(
            self.later_seats_url, {"seats": [self.seats[3].pk], "replace_draft": "1"}
        )
        new = Reservation.objects.get(performance=self.later_performance)
        self.assertRedirects(response, reverse("reservation_form", args=[new.pk]))
        draft.refresh_from_db()
        self.assertEqual(draft.status, Reservation.Status.CANCELLED)

    def test_draft_created_in_another_tab_asks_for_confirmation(self):
        draft = self.draft()
        response = self.client.post(self.later_seats_url, {"seats": [self.seats[3].pk]})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"], None,
            "Máte jinou rozpracovanou rezervaci. Potvrďte, že ji chcete zrušit.",
        )
        self.assertContains(response, 'name="replace_draft" value="1"')
        draft.refresh_from_db()
        self.assertEqual(draft.status, Reservation.Status.DRAFT)

    def test_returning_to_same_performance_reports_released_selection(self):
        self.draft()
        response = self.client.get(reverse("seat_selection", args=[self.performance.pk]))
        self.assertContains(response, "Předchozí nepotvrzený výběr byl uvolněn.")
        self.assertNotContains(response, "Máte rozpracovanou rezervaci na")
        self.assertNotContains(response, "Zpět k rezervaci")

    def test_plain_seat_selection_has_no_release_message(self):
        response = self.client.get(reverse("seat_selection", args=[self.performance.pk]))
        self.assertNotContains(response, "Předchozí nepotvrzený výběr byl uvolněn.")
        self.assertContains(response, ">Pokračovat</button>")
