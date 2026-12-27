import os,time
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from kids.common import require,run,capture,load,digest
SCOPES=['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.force-ssl']
def youtube():
    require('YOUTUBE_CLIENT_ID','YOUTUBE_CLIENT_SECRET','YOUTUBE_REFRESH_TOKEN','YOUTUBE_CHANNEL_ID')
    credentials=Credentials(None,refresh_token=os.environ['YOUTUBE_REFRESH_TOKEN'],token_uri='https://oauth2.googleapis.com/token',client_id=os.environ['YOUTUBE_CLIENT_ID'],client_secret=os.environ['YOUTUBE_CLIENT_SECRET'],scopes=SCOPES)
    credentials.refresh(Request())
    yt=build('youtube','v3',credentials=credentials,cache_discovery=False)
    channels=yt.channels().list(part='id,contentDetails,status',mine=True).execute()['items']
    match=[x for x in channels if x['id']==os.environ['YOUTUBE_CHANNEL_ID']]
    if len(match)!=1:raise ValueError('OAuth account is not the intended YouTube channel')
    return yt,match[0]['contentDetails']['relatedPlaylists']['uploads']
def lookup(yt,playlist,marker):
    # Own uploads playlist includes private uploads. Search recent 100, exact marker.
    found=[]; token=None
    for _ in range(2):
        response=yt.playlistItems().list(part='contentDetails',playlistId=playlist,maxResults=50,pageToken=token).execute()
        ids=[x['contentDetails']['videoId'] for x in response['items']]
        if ids:
            for x in yt.videos().list(part='snippet,status',id=','.join(ids)).execute()['items']:
                if marker in x['snippet']['description'].splitlines():found.append(x)
        token=response.get('nextPageToken')
        if not token:break
    if len(found)>1:raise ValueError('Duplicate marker detected, stop')
    return found[0] if found else None
def upload(yt,manifest,video):
    public=os.getenv('PUBLISH_MODE','public')=='public'
    body={'snippet':{'title':manifest['title'],'description':manifest['description'],'tags':manifest['tags'],'categoryId':'27','defaultLanguage':manifest.get('language','ta'),'defaultAudioLanguage':manifest.get('language','ta')},'status':{'privacyStatus':'public' if public else 'private','selfDeclaredMadeForKids':True,'containsSyntheticMedia':True},'paidProductPlacementDetails':{'hasPaidProductPlacement':False}}
    req=yt.videos().insert(part='snippet,status,paidProductPlacementDetails',body=body,media_body=MediaFileUpload(str(video),mimetype='video/mp4',chunksize=8*1024*1024,resumable=True),notifySubscribers=False)
    response=None
    while response is None:
        # Retry chunks of same resumable session, never issue a second insert on uncertainty.
        _,response=req.next_chunk(num_retries=3)
    return response['id']
class FinishError(RuntimeError):
    def __init__(self,rolled_back):
        self.rolled_back=rolled_back
        super().__init__('YouTube publication or processing verification failed')
def verify_finish(yt,vid,thumb,allow_republish=False):
    was_public=False
    try:
        initial=yt.videos().list(part='status',id=vid).execute()['items'][0]['status']
        was_public=initial.get('privacyStatus')=='public' 
        yt.thumbnails().set(videoId=vid,media_body=MediaFileUpload(str(thumb),mimetype='image/jpeg')).execute(num_retries=3)
        status=yt.videos().list(part='status',id=vid).execute()['items'][0]['status']
        if status.get('selfDeclaredMadeForKids') is not True:raise ValueError('Audience not confirmed')
        initial_private=status.get('privacyStatus')!='public'
        if initial_private and os.getenv('PUBLISH_MODE','public')!='staged' and not allow_republish:
            raise ValueError('Direct public status not confirmed')
        # In staged mode, the video stays private through thumbnail and processing.
        processed=False
        for _ in range(20):
            state=yt.videos().list(part='status',id=vid).execute()['items'][0]['status'].get('uploadStatus')
            if state=='processed':processed=True;break
            if state in ('failed','rejected','deleted'):raise ValueError('YouTube processing failed')
            time.sleep(15)
        if not processed:raise ValueError('YouTube processing not confirmed within time limit')
        if initial_private:
            yt.videos().update(part='status',body={'id':vid,'status':{'privacyStatus':'public','selfDeclaredMadeForKids':True,'containsSyntheticMedia':True}}).execute(num_retries=3)
            was_public=True
        status=yt.videos().list(part='status',id=vid).execute()['items'][0]['status']
        if status.get('privacyStatus')!='public' or status.get('selfDeclaredMadeForKids') is not True:raise ValueError('Public status or audience not verified')
        return
    except Exception:
        # Compensating rollback only for a video we actually observed or made public.
        rolled_back=False
        if was_public:
            try:
                yt.videos().update(part='status',body={'id':vid,'status':{'privacyStatus':'private','selfDeclaredMadeForKids':True,'containsSyntheticMedia':True}}).execute(num_retries=2)
                rolled_back=yt.videos().list(part='status',id=vid).execute()['items'][0]['status'].get('privacyStatus')=='private'
            except Exception:print('CRITICAL: could not confirm rollback to private; inspect channel.')
        raise FinishError(rolled_back) from None
def gh(args): return capture(['gh',*args,'--repo',os.environ['GITHUB_REPOSITORY']])
def release_exists(tag):
    import subprocess
    q=subprocess.run(['gh','release','view',tag,'--repo',os.environ['GITHUB_REPOSITORY'],'--json','tagName'],capture_output=True)
    if q.returncode==0:return True
    # Only a known not-found is a negative; network/auth failure is not.
    if 'not found' in q.stderr.decode(errors='ignore').lower():return False
    raise RuntimeError('Cannot confirm GitHub release state')
def archive(tag,folder):
    folder=Path(folder); assets=[folder/x for x in ('episode.mp4','thumbnail.jpg','manifest.json','qa.json')]
    if not release_exists(tag):
        gh(['release','create',tag,'--title',tag,'--notes','Automated QA-passed episode archive.','--prerelease'])
    # Only before a publish intent exists; overwrite partial assets deterministically.
    gh(['release','upload',tag,*map(str,assets),'--clobber'])
def download(tag,folder):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    gh(['release','download',tag,'--dir',str(folder),'--clobber','--pattern','episode.mp4','--pattern','thumbnail.jpg','--pattern','manifest.json','--pattern','qa.json'])
    qa=load(folder/'qa.json')
    if digest(folder/'episode.mp4')!=qa['sha256'] or digest(folder/'thumbnail.jpg')!=qa['thumbnail_sha256']:raise ValueError('Release asset integrity failed')
    return load(folder/'manifest.json')
