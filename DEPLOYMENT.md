# Cloud Deployment Guide - Smart Traffic Management System

This guide explains how to deploy your Smart Traffic Management System to a public live cloud server (**Render** or **Vercel**).

---

## 🏆 Recommended Platform: Render

**Render** (render.com) is the **best platform** for this project because:
1. **Full Python/WSGI Support**: Runs `gunicorn` natively with multi-threading.
2. **Persistent State Machine**: Supports in-memory timer countdowns and live polling without cold-start resets.
3. **SQLite Database Support**: Runs database migrations and seed scripts (`python seed.py`) seamlessly during deployment.
4. **Free Tier**: Includes a 100% free web service tier ideal for college project demonstrations.

---

## 🚀 Option 1: Deploy to Render (Recommended - 3 Minutes)

### Step 1: Push Project to GitHub
1. Create a new repository on GitHub named `smart-traffic-management`.
2. Push your committed local repository to GitHub:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/smart-traffic-management.git
   git branch -M main
   git push -u origin main
   ```

### Step 2: Deploy on Render
1. Go to **[Render.com](https://render.com)** and log in / create a free account.
2. Click **New +** $\rightarrow$ **Web Service**.
3. Connect your GitHub account and select your `smart-traffic-management` repository.
4. Render will automatically detect the configuration from `render.yaml`:
   - **Name**: `smart-traffic-management`
   - **Environment**: `Python`
   - **Build Command**: `pip install -r requirements.txt && python seed.py`
   - **Start Command**: `gunicorn app:app`
5. Select the **Free** instance plan and click **Create Web Service**.
6. Within ~2 minutes, your project will be live at a public URL like:
   `https://smart-traffic-management.onrender.com`

---

## ⚡ Option 2: Deploy to Vercel

If you prefer deploying via Vercel CLI:

### Step 1: Install Vercel CLI
```bash
npm install -g vercel
```

### Step 2: Deploy Command
Run the following command from the project root directory:
```bash
vercel --prod
```

Follow the interactive prompts to log in and select your deployment environment. Vercel will process `vercel.json` and host your Flask app on Vercel Serverless Functions.

---

## 📄 Created Deployment Files in Repository

- [Procfile](file:///Users/sanyamkothari/Desktop/PROJECT/FinalYearProject/Procfile): Instructs WSGI server to run `gunicorn app:app`.
- [render.yaml](file:///Users/sanyamkothari/Desktop/PROJECT/FinalYearProject/render.yaml): Infrastructure-as-code specification for 1-click Render deployment.
- [vercel.json](file:///Users/sanyamkothari/Desktop/PROJECT/FinalYearProject/vercel.json): Serverless configuration for Vercel deployment.
- [requirements.txt](file:///Users/sanyamkothari/Desktop/PROJECT/FinalYearProject/requirements.txt): Includes production WSGI server `gunicorn`.
