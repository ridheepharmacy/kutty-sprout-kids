# Curiosity explainer publishing update (29 Dec 2026)

New daily episodes are original vertical 720x1280 animated science explainers for curious children, rendered on the existing free public GitHub runner. Twelve carefully scripted topics have different animated mechanisms (ship buoyancy, gears, shadows, bridges, water cycle, plant growth, magnets, moon phases, wheels, wind, levers, sound). The daily scheduler alternates natural spoken Tamil with Tanglish loanwords and English on separate calendar days. Each topic has its own two separately voiced phrases per scene, open-source neural narration, moving projected 3-D geometry, captions, native portrait cover and technical QA. English uses Kokoro-82M af_heart (Apache-2.0, https://huggingface.co/hexgrad/Kokoro-82M; ONNX code MIT, https://github.com/thewh1teagle/kokoro-onnx), Tamil retains attributed Piper Rasa (CC BY 4.0). This is stylized procedural animation, not photorealistic generative video or copied reference footage. No paid service or background music. The curated seed catalogue permits 24 unique topic/language episodes; more genuinely distinct topic/animation plans must be added before exhaustion; the pipeline stops rather than recycle. The original archive and exact-day duplicate protections are unchanged. Five eligible same-language portrait explainers form the weekly compilation. Legacy landscape clips are not mixed into this format.

# Story-format publishing update (28 Dec 2026)

Future episodes follow original little green seed-sprout character Sprouty (ஸ்ப்ரூட்டி) through a cold-open mystery, attempts, guessing moment, discovery, and happy resolution. Tamil days use contemporary informal spoken Tamil with familiar Tanglish loanwords written phonetically in Tamil script, preserving legible captions and the existing Tamil Piper voice. English days remain English. The original subject animations are presented with an animated expressive mascot in a picture-book stage. Scripts must pass both deterministic language, story and caption fit validation and automated editorial review; existing media QA remains unchanged. The alternating calendar and public publishing schedule are unchanged. Existing public uploads are not modified; new weekly compilations wait for five story-format episodes in the same language.

# Publishing update: alternate single-language episodes

From 28 December 2026 IST, Tamil-only and English-only daily episodes alternate by calendar date. Each episode has two utterances in the selected language per scene, matching narration, captions, visual labels, thumbnail and YouTube language metadata. The existing bilingual video and original archive are preserved. Weekly compilation selects five unused episodes in the same recorded language, skipping legacy bilingual sources and waiting until five are available. Both schedules and all quality gates remain in place. The daily and weekly workflow display names are historical.

# Deployment update: licensed offline narration

The deployed pipeline uses Piper neural TTS on the free GitHub Actions runner, not Microsoft Edge Read Aloud. No speech API key, paid service, or EDGE_TTS_ALLOWED flag is required. Old Edge TTS and word-boundary instructions below describe the preserved original archive and are superseded for this deployment. The subtitle cues represent measured full utterances; no word-level timing is invented. Audio contains narration only; original media, caption and editorial QA checks remain required. Groq may return HTTP 403; the original Gemini review fallback is retained.

Tamil voice: tinisoft Piper Rasa Female medium, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); trained on AI4Bharat Rasa (Praveen Srinivasa Varadhan, Ashwin Sankar, Giri Raju and Mitesh M. Khapra, INTERSPEECH 2024; https://huggingface.co/datasets/ai4bharat/Rasa). Voice model: https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium. English voice: Piper LJSpeech medium (Rhasspy, MIT model repository; public-domain LJSpeech corpus). Both are synthetic speech; audio timing and levels are adapted for this video.

---

# KuttySprout Kids — $0-first autonomous bilingual YouTube channel
**Release:** 1.0 • Documentation verified 21 Dec 2026 • Python 3.11 • GitHub Actions

## Status and limits (read first)
This is a connected, source-complete implementation using actual HTTP API requests, actual Edge speech streaming, a real 24 fps renderer, FFmpeg QA and resumable YouTube uploads. No mocked provider, placeholder video or paid API call. The branding assets have been generated. Local source compilation, catalogue uniqueness, Tamil font shaping and visual layout tests passed. **Live provider/YouTube authentication, full video rendering via MoviePy/edge-tts and upload have not been exercised in this workspace because your account keys and channel are not available.** Run the one-time preflight before activation; its success is not proof of public upload, which the first daily run verifies.
 
This is zero-touch *in normal successful operation*, not a lifetime SLA. Free quotas, APIs, voices, OAuth grants, account privileges, terms and schedules can change. Fail-closed runs can miss a day; there is no promise of 365/365 uploads or YouTube acceptance. The 512 original rhyme themes, 278 learning objectives and 298 drawing projects comprise 1,088 distinct curriculum keys. Since rotation allocates one drawing every three episodes, the initial fixed catalogue supports up to 834 successful daily episodes before its shortest track (learning) is exhausted. It intentionally stops rather than recycle. Future curriculum additions are maintenance, not daily approval. Not all combinations are equivalently distinct from YouTube's editorial standpoint.
 
**Never enable billing.** Use GitHub Free public repository, Google AI Studio unbilled project, Groq Free plan, Cloudflare Workers Free, and a separate no-billing YouTube Cloud API project. If any service demands a paid subscription/card for your account, do not upgrade. Provider availability is not guaranteed in every country/account. Groq's default model is an open-weight model hosted by Groq; it is NOT an OpenAI API call.
 
**Voice usage:** edge-tts is a third-party client for the online Microsoft Edge read-aloud service, not an officially guaranteed free commercial TTS API. Commercial-use authorization of that service via this wrapper is not established here; clarify rights for a monetized channel before setting EDGE_TTS_ALLOWED=yes. The code changes neural voices on retries and never circumvents throttles. If the terms do not permit your use, do not activate it. No claim of perpetual free commercial access or guaranteed copyright/Content ID immunity is made. No existing recordings or melodies are bundled; background music is algorithmically synthesized.
 
**Public vs safe-stage:** default PUBLISH_MODE=public directly requests public visibility. YouTube requires a returned video ID before setting its custom thumbnail, so a direct-public video could be briefly visible before thumbnail/processing confirmation; if anything fails, rollback to private is attempted, but API failure can prevent rollback. Set PUBLISH_MODE=staged for the stronger guarantee that technical QA, upload processing and thumbnail succeed before automatic promotion to Public. This remains entirely zero-approval. No manual video review/upload is needed in either mode. For child-directed content, automated checks cannot ensure perfect editorial quality; YouTube may reject monetization or apply content restrictions.
 
### Architecture
    Safe curriculum -> Gemini JSON -> Groq fallback / second editorial call
          -> ten bilingual narration scenes -> edge-tts real word timings
          -> Cloudflare FLUX abstract illustration + original procedural art
          -> MoviePy 24fps + FFmpeg -> original WAV music + normalized speech
          -> technical QA + title/thumbnail -> GitHub Releases verified hash
          -> durable git intent -> resumable YouTube upload -> thumbnail/status check
          -> commit successful history or record failure
    Sundays -> last five uncompiled episodes -> hash checks -> FFmpeg concat
          -> chapters + original montage thumbnail -> QA -> upload -> journal
 
- The default daily workflow runs 08:47 IST and checks again 15:47 IST (03:17/10:17 UTC). Backup skips a confirmed upload. Weekly compilation runs Sunday 11:13 IST, retry 18:13 IST (05:43/12:43 UTC). Times are triggers, NOT guaranteed public posting times.
- Shared concurrency serializes daily, weekly and preflight; history is committed before every upload intent. A lost/ambiguous insert response will never automatically initiate a second insert. Recovery searches the own-channel uploads playlist and unique metadata marker, or verifies a saved video ID. If still uncertain it intentionally stops that date rather than risk duplication.
- Up to three generation attempts per episode/week across retry triggers; providers alternate; voice alternates. Failed generation/technical QA never reaches the uploader. API resumable chunk and thumbnail retries operate on the same upload/ID.
- Rhyme is an original rhythmic spoken recitation, not an AI singing voice. Procedural melodies are written from seeded notes, no licensed music loops. Visual subjects are rendered with exact, deterministic shapes, colors, animal silhouettes and drawing components; AI art is screened and used only as a decorative layer, with original art as fallback. No stock slides, no fake AI-generated factual diagram.
- Screen captions are burned in, word-synced using real TTS offsets; simultaneous title labels are Tamil/English, narration alternates within each scene, not separate language uploads. The audio-normalization target is −16 LUFS.
- Daily QA decodes all AV, checks H.264/AAC, 1280×720, duration, A/V sync, black frames, silence, integrated loudness, peak, visual changes, font glyphs/Tamil shaping, actual decoded caption samples for both languages (ten each), and JPEG size/contrast. Caption text and provider critique are quality aids, not a guarantee of linguistic accuracy or age suitability.
- GitHub release assets are public. Each QA-passed episode is archived with a manifest, SHA-256 checks and thumbnail. Retention defaults to 35 days once published, and unresolved intents are retained. This limits nonessential storage. It is not an indefinite backup. Do not add sensitive scripts, source media, API keys or personal data to a public repository.
- Weekly compiles 5 distinct recent successful, not previously compiled episodes. It adds chapter timestamps and a mosaic thumbnail; reuses whole episodes rather than pretending to produce new weekly lessons. It runs only if five are available. This can still be seen as repetitive by YouTube, so compilation eligibility is not assured.
 
## PHASE 1 — Setup and copy
**Brand:** KuttySprout Kids (குட்டி ஸ்ப்ரவுட்), @KuttySproutKids. Check availability and trademark conflicts yourself before committing to a name; no formal clearance was performed.
Backups: KuttyBloom Kids (@KuttyBloomKids); Tamil Tots World (@TamilTotsWorld); Chutti Learning Club (@ChuttiLearningClub); Little Mozhi Kids (@LittleMozhiKids).
Target: Tamil-speaking families with ages 3–6 in India and diaspora. Content first, not clickbait or targeting children by presumed spending power.
 
1. Sign in at https://youtube.com. Profile > Create a channel (or switch/create your brand channel). Use the brand and available handle.
2. Open https://studio.youtube.com, Customization > Profile/Branding (UI names may vary). Upload branding/KuttySprout_Logo_800x800.png and branding/KuttySprout_Banner_2560x1440.png. The banner's text sits in the center 1546×423 safe area. Click Publish. Both artwork PNGs are included; the generator is branding/generate_branding.py. Regenerate on Linux with Noto Sans Tamil and RAQM: python branding/generate_branding.py.
3. Paste the channel description:
 
Welcome to KuttySprout Kids!
Discover a colourful world of Tamil and English rhymes, preschool learning, numbers, colours, shapes, animals, phonics and easy drawing activities. Our bilingual videos help little learners explore, imagine and develop their vocabulary in both languages through cheerful animations and playful learning. Created for Tamil-speaking families around the world.
 
குட்டி ஸ்ப்ரவுட் உலகிற்கு உங்களை அன்புடன் வரவேற்கிறோம்!
தமிழ் மற்றும் ஆங்கிலத்தில் குழந்தைகளுக்கான பாடல்கள், எண்கள், வண்ணங்கள், வடிவங்கள், விலங்குகள், எழுத்துகள் மற்றும் எளிய ஓவியப் பயிற்சிகள் மூலம் மகிழ்ச்சியாகக் கற்றுக்கொள்வோம்!
 
4. Studio > Settings > Channel > Basic info: Country of residence India. Keywords (comma-separated):
KuttySprout Kids, Tamil English kids, Tamil rhymes, தமிழ் குழந்தை பாடல்கள், bilingual preschool, Tamil preschool, Tamil phonics, nursery rhymes Tamil English, குழந்தைகளுக்கான தமிழ், Tamil colours numbers shapes, preschool drawing, early learning Tamil English, Tamil diaspora kids, Tamil learning at home, Tamil vocabulary
 
5. Studio > Settings > Channel > Advanced settings > Audience: Yes, set this channel as made for kids. Save. Settings > Channel > Feature eligibility / Features: verify phone number so custom thumbnails work. Enable 2-Step Verification on Google.
6. Studio > Settings > Upload defaults > Basic info: Public; Advanced: Category Education, language Tamil (both languages are included), Standard YouTube License. API uploads use explicit properties instead of relying on UI defaults. No paid promotion, and conservative AI use disclosure is set on every API upload.
7. Optional description template for uploads via Studio (automation uses a unique version):
 
Today's activity: [English topic] — [Tamil topic].
Learn together through simple Tamil and English narration, original animated examples and gentle practice.
For ages 3–6 with family support. Original procedural animation and music. AI-assisted script, narration and selected decorative illustrations.
தமிழ் மற்றும் ஆங்கிலத்தில் மகிழ்ச்சியாகக் கற்றுக்கொள்வோம்!
 
## PHASE 2 — One-time setup checklist
**Fast path ~15 minutes of active copying if pre-existing free accounts, Git, Python, permissions and phone verification are ready.** A new account, verification, installing software, terms review and first render may make this 30–60+ minutes. Never paste secrets into chat or source files.
 
### 0–3 min: Create channel and GitHub repository
- Do Phase 1 above.
- https://github.com/new > New public repository, name kuttysprout-automation, no initialized README.
- Extract the ZIP. Open PowerShell **inside Kids_Daily_Auto_YouTube**, with Python 3.11 and Git installed (https://www.python.org/downloads/ and https://git-scm.com/downloads). Ensure hidden .github is present.
 
    git init -b main
    git add .
    git commit -m "Launch KuttySprout automation"
    git remote add origin https://github.com/YOUR_USERNAME/kuttysprout-automation.git
    git push -u origin main
 
Authenticate through GitHub when prompted. Do not put client_secret JSON inside the repo or upload it. Verify three workflow YAML files and history.json are on main. Repo Settings > Actions > General > Workflow permissions: Read and write; save (organization policy must allow). Use standard ubuntu-latest only, no paid runners, no billing method, no external PR workflows. Do not allow untrusted collaborators to change the automation. GitHub Actions should be allowed; workflows must live on default branch.
 
### 3–6 min: Free content providers
A. **Gemini**: https://aistudio.google.com/api-keys -> create/copy API key from an eligible unbilled AI Studio project. Check the project shows Free tier and the model quota covers gemini-3.1-flash-lite in AI Studio; if not, set GEMINI_MODEL to an available **free** generateContent text/multimodal model. Do not enable billing. Key is GEMINI_API_KEY.
B. **Groq**: https://console.groq.com/keys -> create key while on Free plan. Key GROQ_API_KEY. Current default openai/gpt-oss-120b is served by Groq (not the OpenAI API); alternative free model may be configured in GROQ_MODEL after checking account limits.
C. **Cloudflare**: https://dash.cloudflare.com -> start Workers AI on Workers Free, keep paid plan disabled. Copy Account ID from account/dashboard, then My Profile > API Tokens > Create Token > custom token. Account permissions: Workers AI Read and Workers AI Edit (if exposed, use the Workers AI API token template or account-scoped inference permissions); restrict to your own account. Copy token once. CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN. FLUX.1 schnell is called over Cloudflare's REST endpoint, text-to-image, four steps. Free daily allowance 10,000 neurons; this design uses one decorative generation per pipeline attempt at most, up to three daily attempts. The local fallback is actual original procedural visuals; Pollinations not required. Check Cloudflare's current plan/usage dashboard. 
D. No Edge TTS key is requested. Check usage rights (see above), and only when appropriate set the repository variable EDGE_TTS_ALLOWED=yes.
 
### 6–11 min: YouTube OAuth, not a YouTube API key
1. Go to https://console.cloud.google.com/ and create a project dedicated to this adult-owned publishing automation (e.g. KuttySprout Publisher). Billing is not required for default YouTube Data API quota. APIs & Services > Library, search YouTube Data API v3, Enable.
2. Google Auth Platform > Get started. If offered, choose **Personal mode** at creation, using the same Google account that owns the intended YouTube channel. This mode is for a single owner and has no seven-day test-token expiration or OAuth verification requirement. It is a one-time project setting. If unavailable, choose External; Branding: app name KuttySprout Publisher, support and developer email your own, then Audience > publish app so status is In production, not Testing. Add the scopes below under Data Access. A personal/limited-audience app may have Google's unverified-app warning/user cap; authorize only your own application and only if the account permits it. If Google blocks consent or requests verification, follow the official process; do not bypass restrictions.
    - https://www.googleapis.com/auth/youtube.upload
    - https://www.googleapis.com/auth/youtube.force-ssl
3. Google Auth Platform > Clients > Create client > Desktop app. Download JSON (client ID and client secret) to Downloads, **outside the repo**. Do not select Web application; the included helper uses the recommended desktop loopback redirect.
4. PowerShell, repo root:
 
    py -3.11 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install google-api-python-client google-auth google-auth-oauthlib
    .\.venv\Scripts\python.exe -m tools.oauth_setup "C:\Users\YOUR_NAME\Downloads\client_secret_....json"
 
   Browser opens on local loopback. Select the channel's owning Google account / intended YouTube brand channel and confirm consent. The helper verifies which channel you authorized. Copy its four output values into GitHub secrets. If wrong channel, revoke grant and repeat. This terminal output contains private credentials; do not screenshot/share it. Close terminal afterward.
5. Refresh token expiration: production/personal avoids the seven-day Testing limit. Tokens may still be revoked, expire due to inactivity or become invalid due to changes. Store securely; no guarantee of permanent OAuth. In case of invalid_grant, repeat only this setup.
6. **Public upload rule as of 2 Nov 2026:** YouTube Data API's old unverified-project forced-private policy has been reversed. Default-quota public/unlisted uploads no longer need the YouTube compliance audit solely for visibility. Quota extensions may still require audit. YouTube's separate platform restrictions/phone verification/security can still prevent an upload. Do not use another person's API client to bypass restrictions. Default quota is currently 100 videos.insert calls, 100 search.list calls and 10,000 units for other methods per day; this workload is well within the normal allocation.
 
### 11–15 min: Paste secrets, test once, activate
Repository Settings > Secrets and variables > Actions > Secrets > New repository secret. Paste exactly these eight secrets:
 
| Secret | Value |
|---|---|
| GEMINI_API_KEY | Key from an unbilled Google AI Studio project |
| GROQ_API_KEY | Groq Free key |
| CLOUDFLARE_ACCOUNT_ID | Your Cloudflare account ID |
| CLOUDFLARE_API_TOKEN | Your restricted Workers AI token |
| YOUTUBE_CLIENT_ID | Local OAuth helper output |
| YOUTUBE_CLIENT_SECRET | Local OAuth helper output |
| YOUTUBE_REFRESH_TOKEN | Local OAuth helper output |
| YOUTUBE_CHANNEL_ID | Intended UC... channel ID from helper |
 
The workflow uses the ephemeral built-in GitHub token as GH_TOKEN; don't create or paste a personal access token for CI.
 
Variables tab > New repository variable:
- EDGE_TTS_ALLOWED = yes only after verifying usage rights and deciding to proceed.
- PUBLISH_MODE = public (as requested) or staged (recommended for safer zero-approval posting).
- GEMINI_MODEL = gemini-3.1-flash-lite, only if eligible in your account; optional default.
- GROQ_MODEL = openai/gpt-oss-120b, optional default.
 
GitHub Actions > One-time provider preflight > Run workflow > main. Wait for green result: OAuth channel verified, both text JSON endpoints returned, real English and Tamil speech word streams generated, and a Cloudflare illustration screening result. A failed image screen yields procedural fallback; the other checks must succeed. This preflight costs only free-tier quota and never uploads a video.
 
After preflight, Actions > Daily bilingual episode > Run workflow > main (one time to begin today). This run actually attempts generation and public upload; no human video approval. It will take longer than the setup copying. Logs should say "Verified Public: VIDEO_ID" only after confirmed. The scheduled workflows continue without a computer left on. If you don't manually run today, the next scheduled trigger starts it. Weekly starts when five successful daily episodes exist.
 
If GitHub asks you to enable workflows, click Enable. Do not change the public repository to private unless you understand its monthly minutes/storage quota. Routine history commits keep an active repo from hitting the public-repo 60-day inactivity scheduling disablement. Missed cron or 60 days of no successful execution may require manual reactivation. GitHub public Actions scheduling is best-effort, not guaranteed.
 
### Pre-publish and recovery
- Run logs and history.json record production attempts, completed public IDs and unresolved intents. History contains no secret values. To stop automation use Actions > workflow > Disable for daily and weekly. Public mode can be switched to staged with a variable without code changes.
- A QA failure attempts alternate provider/voice and original art; after three attempts for that key, later trigger will not exceed that limit. If failed, no new insert. If upload result ambiguous, a durable intent plus exact marker prevents duplicate inserts; do not delete the intent without checking YouTube. A failed day may be missed entirely; no backlog batch floods the channel.
- Auth revoked, forced private, YouTube rejection, custom thumbnail restriction, compiler errors, unavailable free tier and service change require owner intervention. There is no promise of maintenance-free operation forever.
- Technical gate tests: python -m unittest discover -s tests -v in Linux with required packages and fonts. Full integration test is the actual first CI run, not a mock or fabricated success result. GitHub Actions installs dependencies each run; packages are version-range constrained but not a byte-pinned supply chain. Review dependency updates.
 
## PHASE 3 — YouTube Kids & monetization, December 2026
- Channel-level and per-video made-for-kids. API writable field is selfDeclaredMadeForKids, not read-only madeForKids. Disclosure containsSyntheticMedia=true conservatively for every upload; no impersonation or misleading photorealism. paidProductPlacementDetails=false.
- No requests for children to subscribe, click dangerous links, reveal data, buy, or contact the creator. No accounts/inputs from children; the script API client is an adult-only production tool. No existing songs/characters or brand logos. Some generated outputs may be flawed despite checks; always comply with provider terms and platform child safety policy.
- High-quality policy demands meaningful learning, age-specific clarity, actual educational/craft demonstrations, coherent narratives, non-sensational titles and thumbnails. Motion and varied lesson structures are useful but NOT sufficient guarantees. No keyword stuffing, no promises of YouTube Kids app admission. Made-for-kids disables personalized ads and features such as comments, notifications, and memberships; actual revenue can be much lower.
- Long form horizontal videos are not Shorts. Watch-page ad eligibility typically requires 1,000 subscribers and 4,000 qualified public long-form watch hours in rolling 365 days (or qualifying Shorts alternative), plus policy eligibility, review, required contracts and linked AdSense. Hitting metrics does not automatically admit you or enable ads. You'll still need the separate one-time YPP/AdSense application once eligible. Mid-rolls can be enabled on eligible monetized videos 8 minutes or more; enable automatic mid-rolls in Studio once accepted. The upload API is not a promise of monetization or automatic mid-roll setup. Minimize interruptions to preschool learning.
- Geography is based on actual viewers, not channel country or stuffing locations into titles. Encourage intelligible bilingual learning, diaspora-friendly examples, searchable topics and accurate titles. No guaranteed 3×–5× uplift.
 
### RPM & watch-time sensitivity (not verified market benchmarks)
YouTube does not publish dependable official Tamil-kids geography-specific RPM. The following are **illustrative planning assumptions only**, not a prediction or guaranteed ad rates. All modeled rates apply only after successful YPP entry and actual monetized viewership.
 
| Audience mix | Low assumed RPM | Middle assumption | High assumed RPM |
|---|---:|---:|---:|
| India-focused | $0.10 | $0.25 | $0.50 |
| US/UK/Canada/Australia/Singapore diaspora-focused | $0.50 | $1.00 | $2.50 |
| 60% India / 40% diaspora using middle assumptions | | $0.55 | |
 
At 100,000 engaged monthly views and $0.55 assumed blended RPM = $55/month, before tax. Actual RPM may be zero, much lower, or higher. Use Studio Analytics geography and revenue after monetization to replace assumptions. 
Watch-time math: qualified watch hours = engaged long-form views × average view duration in minutes ÷ 60. A 2.5 min video watched 60% = 1.5 min. A 12.5 min compilation watched 40% = 5 min. Model with 30 episodes and 4 compilations/month, views arriving within month, 0.5% view-to-net-subscriber conversion, constant view production and no extra catalogue traffic:
 
| Scenario | Views per daily / weekly video | Watch hours / month | Subs / month | Time to both thresholds |
|---|---:|---:|---:|---|
| Slow | 100 / 150 | 125 | 18 | Not eligible at steady state: < 4,000h in 12 months |
| Moderate | 500 / 800 | 642 | 91 | ~11 months; watch-time target ~6.2 months |
| Strong | 2,000 / 4,000 | 2,833 | 380 | ~2.6 months; watch-time target ~1.4 months |
 
These are conditional calculations, not claims about future traffic or YPP approval. Real discovery, subscriber conversion, retention and engagement may be much worse or better, and compilations may cannibalize daily views. No automatic guaranteed income.
 
## Current primary references checked 21 Dec 2026
- YouTube API change reversing forced-private: https://developers.google.com/youtube/data/revision_history (Nov 2, 2026)
- YouTube quota and audit: https://developers.google.com/youtube/data/guides/quota_and_compliance_audits and https://developers.google.com/youtube/data/determine_quota_cost
- YouTube videos status fields: https://developers.google.com/youtube/data/reference/rest/v3/videos
- Google Auth Platform personal mode: https://support.google.com/cloud/answer/15544987 ; OAuth token expiration: https://developers.google.com/identity/protocols/oauth2
- Limited audience verification exceptions: https://support.google.com/cloud/answer/13464323
- Desktop OAuth: https://developers.google.com/identity/protocols/oauth2/native-app
- Made for Kids setting: https://support.google.com/youtube/answer/9527654 ; phone verification: https://support.google.com/youtube/answer/9722880
- GitHub Actions free and schedule: https://docs.github.com/en/billing/concepts/product-billing/github-actions and https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows ; releases: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- Cloudflare models/pricing: https://developers.cloudflare.com/workers-ai/models/flux-1-schnell/ and https://developers.cloudflare.com/workers-ai/platform/pricing/
- Groq Free limits: https://console.groq.com/docs/rate-limits ; Gemini AI Studio: https://aistudio.google.com/docs/get-started
- edge-tts online service: https://github.com/rany2/edge-tts ; verify actual intended-use authorization with Microsoft (public Q&A is not legal permission).
- YouTube Kids high-quality principles: https://support.google.com/youtube/answer/10774223
- Monetization policy: https://support.google.com/youtube/answer/1311392
- YPP: https://support.google.com/youtube/answer/72851 ; midroll: https://support.google.com/youtube/answer/6175006
- Made for Kids restrictions: https://support.google.com/youtube/answer/9632097 ; RPM: https://support.google.com/youtube/answer/9314357 ; AI disclosure: https://support.google.com/youtube/answer/14328491
