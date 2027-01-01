# QR Drop
Share files with a QR code (optional password, download limit, expiry).

## Local run
    pip install -r requirements.txt
    streamlit run app.py

## Deploy
1. Supabase: create a project and a private Storage bucket named `qrdrop`.
2. Push these files to a GitHub repo.
3. share.streamlit.io: Create app, pick the repo, main file `app.py`.
4. App Settings, Secrets:

        SUPABASE_URL = "https://xxxx.supabase.co"
        SUPABASE_KEY = "your secret key"
        APP_URL = "https://your-app.streamlit.app"

Never commit the secret key. Files are deleted when the download limit is reached;
expired files are cleaned up when someone visits the app.
