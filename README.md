# QR Drop
Files-a QR code aa share pannunga (optional password).

## Local run
    pip install -r requirements.txt
    streamlit run app.py

## Deploy
1. supabase.com -> New project -> Storage -> New bucket `qrdrop` (Public OFF).
2. GitHub-la new repo create panni indha files ellam upload pannunga.
3. share.streamlit.io -> Create app -> repo select -> main file `app.py`.
4. App Settings -> Secrets:

        SUPABASE_URL = "https://xxxx.supabase.co"
        SUPABASE_KEY = "your secret (service_role) key"
        APP_URL = "https://your-app.streamlit.app"

Secret key-a GitHub-la podavae koodathu.
Expired files yaaravathu open panna try pannumbothu thaan delete aagum.
Download pannina udane file delete aagum (one-time QR).
