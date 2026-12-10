from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from accounts.models import User
from .models import Subscription, UserPreferences

class Stage4ModelTests(TestCase):
    def test_premium_subscription_is_active_until_expiry(self):
        user=User.objects.create_user(username="testpremium",password="StrongPass123!")
        sub=Subscription.objects.create(user=user,plan="PREMIUM6",price=6,expires_at=timezone.now()+timedelta(days=30))
        self.assertTrue(sub.is_premium)
        sub.expires_at=timezone.now()-timedelta(days=1)
        sub.save()
        self.assertFalse(sub.is_premium)
    def test_preferences_default_to_system_theme(self):
        user=User.objects.create_user(username="testprefs",password="StrongPass123!")
        pref=UserPreferences.objects.create(user=user)
        self.assertEqual(pref.theme,"system")
        self.assertTrue(pref.email_notifications)
