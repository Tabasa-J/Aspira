import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AspiraWeb.settings')
django.setup()

from django.contrib.auth.models import User
from django.test import Client

USERNAME = 'testuser01'
EMAIL = 'testuser01@example.com'
PASSWORD = 'testpass123'

user, created = User.objects.get_or_create(username=USERNAME, defaults={'email': EMAIL})
if created:
    user.set_password(PASSWORD)
    user.save()
    print('Created test user')
else:
    # ensure password is set to known value for test
    user.set_password(PASSWORD)
    user.save()
    print('Test user existed; password reset')

c = Client()

print('\nTrying login with username...')
resp = c.post('/login/', {'username': USERNAME, 'password': PASSWORD}, follow=True)
print('Status code:', resp.status_code)
print('Redirect chain:', resp.redirect_chain)
print('Final path:', resp.request.get('PATH_INFO'))
print('Contains index text ("index" present?):', 'index' in resp.content.decode().lower())

print('\nTrying login with email...')
resp2 = c.post('/login/', {'username': EMAIL, 'password': PASSWORD}, follow=True)
print('Status code:', resp2.status_code)
print('Redirect chain:', resp2.redirect_chain)
print('Final path:', resp2.request.get('PATH_INFO'))
print('Contains index text ("index" present?):', 'index' in resp2.content.decode().lower())
