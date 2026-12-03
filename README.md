# Vridhi Studio

Browser-based music video production by Vridhi Pages — Learn. Create. Grow.

## Streamlit Community Cloud
1. Sign in at https://share.streamlit.io/ with GitHub.
2. Create an app from `vridhi-pages/vridhi-studio`, branch `main`, entry point `app.py`.
3. Select Python 3.12 if offered. Deploy. FFmpeg and fonts are installed through packages.txt.
4. Restrict app access where supported if you intend to use private media.

Upload original or commercially licensed music and artwork, record license evidence privately, choose render settings, and preview the results. The app creates H.264/AAC MP4, optional vertical preview, branded thumbnail, SEO metadata and a private rights/checklist file. Generated outputs are available in the current browser session; they are not published or committed to GitHub. No keys or subscriptions are required by the app. AI generation is external via copyable prompts; provider fees and commercial rights may apply.

Cloud mode caps the main video at 10 minutes (1080p at 2 minutes), and uploads at 30 MB each. This is intentionally conservative for shared free hosting. Actual quotas and render performance depend on hosting. Supply varied original tracks; do not mass-produce repetitive loops. Use the YouTube Studio disclosure setting when required. Uploads are processed on the cloud host, not locally. Do not upload sensitive material to a public app. No automatic YouTube publishing.

## Optional local run
Install FFmpeg and FFprobe and use Python 3.11 or 3.12:
```sh
pip install -r requirements.txt
streamlit run app.py
```

Brand colors: #101827, #51D5AD, #FFFFFF.
