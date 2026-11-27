# Silver Jubilee Invitation Studio

A local Streamlit app for a minimal emerald-and-gold animated anniversary invitation.

## Run on Windows

1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Open PowerShell in the extracted folder.
4. Run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run without activating the environment:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

The app opens in your browser at the local Streamlit address.

## Features
- Editable names, date, time, venue and RSVP
- Google Maps search QR code
- 1080 × 1920 PNG output
- 12-second MP4 animation (15 fps)
- Minimal emerald / champagne-gold design

## Note
The QR code opens a Google Maps search for the venue text. Confirm the correct hotel pin before distributing the invitation. The supplied date and venue details are editable in the app.
