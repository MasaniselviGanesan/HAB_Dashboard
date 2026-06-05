# HAB Dashboard 🦠

## Description
A comprehensive Streamlit-based web application for real-time monitoring of Harmful Algal Bloom (HAB) metrics. The dashboard visualizes critical water quality parameters (Turbidity, Temperature, TDS, and pH) fetched from IoT sensors via the ThingSpeak API. It includes an automated alert system using Twilio to send SMS notifications when any parameter exits safe thresholds.

## Features
- **Real-Time Data**: Fetches and cleans live IoT sensor data from ThingSpeak.
- **Visual Analytics**: Interactive trend charts powered by Plotly for historical parameter tracking.
- **Automated Alerts**: Real-time SMS alerts via Twilio when parameters reach 'DANGER' levels.
- **Smart Status Tracker**: Color-coded metric cards and overall system status indicators to provide a quick summary.
- **Auto-Refresh**: Data refreshes automatically every 15 seconds.

## Tech Stack
- **Language**: Python
- **Framework**: Streamlit
- **Data Manipulation**: Pandas
- **Visualization**: Plotly Express
- **API Communication**: Requests
- **SMS Integration**: Twilio REST API

## Setup steps
1. Ensure you have Python installed (>=3.8).
2. Clone this repository and move into it.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up your [Twilio](https://www.twilio.com/) API credentials as environment variables or inside a `.env` file for local development:
   - `TWILIO_ACCOUNT_SID`
   - `TWILIO_AUTH_TOKEN`
   - `TWILIO_FROM`
   - `TWILIO_TO`
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Deployment steps (Streamlit Cloud)
To deploy this application to [Streamlit Cloud](https://share.streamlit.io/), follow these simple steps:
1. **Push your code to GitHub**.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and log in with your GitHub account.
3. Click on **New app**.
4. Select your **repository** (e.g. `MasaniselviGanesan/HAB_Dashboard`).
5. Select the **branch** (should be `main`).
6. Set the **Main file path** to `app.py`.
7. **Important**: Click on "Advanced settings" to configure your **Secrets** (Environment variables) in exactly this TOML format:
   ```toml
   TWILIO_ACCOUNT_SID="your_account_sid"
   TWILIO_AUTH_TOKEN="your_auth_token"
   TWILIO_FROM="your_twilio_number"
   TWILIO_TO="your_target_number"
   ```
8. Click **Deploy!**
9. ## Project Components ##

This repository contains the dashboard and software components of the Smart Aquaculture Monitoring System.

Note:
- Raw datasets are not included due to project size and research constraints.
- Hardware firmware and device-specific code are not publicly released.
- Sample data and screenshots are provided for demonstration purposes.
