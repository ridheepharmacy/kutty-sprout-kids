"""One-time desktop OAuth consent; prints secrets locally. Never commit output."""
import argparse
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from kids.publish import SCOPES
p=argparse.ArgumentParser();p.add_argument('client_json');a=p.parse_args()
flow=InstalledAppFlow.from_client_secrets_file(a.client_json,SCOPES)
cred=flow.run_local_server(port=0,prompt='consent',access_type='offline')
if not cred.refresh_token:raise RuntimeError('No refresh token; revoke old grant and repeat.')
yt=build('youtube','v3',credentials=cred,cache_discovery=False)
channels=yt.channels().list(part='id,snippet',mine=True).execute()['items']
for ch in channels:print('Channel:',ch['snippet']['title'],ch['id'])
if len(channels)!=1:raise RuntimeError('Select the intended channel when granting access.')
print('YOUTUBE_CHANNEL_ID='+channels[0]['id'])
print('YOUTUBE_CLIENT_ID='+cred.client_id)
print('YOUTUBE_CLIENT_SECRET='+cred.client_secret)
print('YOUTUBE_REFRESH_TOKEN='+cred.refresh_token)
