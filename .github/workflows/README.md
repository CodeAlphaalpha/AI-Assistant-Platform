# GitHub Actions Workflows

This directory contains CI/CD pipelines for the AI Assistant Platform.

## 📋 Workflows

### 1. CI Pipeline (`ci.yml`)
**Status:** ✅ Active (runs on every push)

Runs on every push to `main` or `develop` branches and on pull requests.

**Jobs:**
- **Backend**: Lint, validate imports, run tests
- **Frontend**: Install dependencies and build
- **Security**: Scan for secrets and ensure `.env` is not committed

**When it runs:**
- Push to `main` or `develop`
- Pull request to `main`

---

### 2. Deploy Pipeline (`deploy.yml`)
**Status:** ⚠️ Manual trigger only (deployment disabled by default)

**Jobs:**
- **Backend**: Deploy to Render
- **Frontend**: Deploy to Vercel

**Current Status:** Disabled (manual trigger only)

---

## 🔧 Setup Deployment

Deployment is currently **disabled** to prevent failures when secrets aren't configured.

### To Enable Deployment:

#### Step 1: Add Secrets to GitHub

Go to: **Repository Settings → Secrets and variables → Actions → New repository secret**

**Backend (Render):**
- `RENDER_API_KEY` - Your Render API key
- `RENDER_SERVICE_ID` - Your Render service ID

**Frontend (Vercel):**
- `VERCEL_TOKEN` - Your Vercel token
- `VERCEL_ORG_ID` - Your Vercel organization ID
- `VERCEL_PROJECT_ID` - Your Vercel project ID

#### Step 2: Enable Auto-Deploy

Edit `.github/workflows/deploy.yml`:

**Change from:**
```yaml
on:
  workflow_dispatch:  # Manual trigger only
  # push:
  #   branches: [main]
```

**To:**
```yaml
on:
  workflow_dispatch:  # Manual trigger option
  push:
    branches: [main]
    tags: ['v*']
```

---

## 🚀 Manual Deployment

Even with deployment disabled on push, you can manually trigger deployment:

1. Go to: **Actions → Deploy Pipeline**
2. Click **Run workflow**
3. Select branch and click **Run workflow**

Note: This requires secrets to be configured.

---

## 📊 Workflow Status

### CI Pipeline ✅
- Runs automatically on push
- Tests backend and frontend
- Security checks
- No secrets required

### Deploy Pipeline ⚠️
- Manual trigger only (default)
- Requires secrets configuration
- Can be enabled for auto-deploy

---

## 🔍 Checking Workflow Status

### View All Runs
1. Go to: **Actions** tab in GitHub
2. See all workflow runs and their status

### View Specific Run
1. Click on a workflow run
2. See jobs and steps
3. View logs and errors

---

## 🐛 Troubleshooting

### CI Pipeline Fails

**Backend lint errors:**
```bash
# Run locally to fix
cd backend
ruff check app/ --fix
```

**Frontend build errors:**
```bash
# Run locally to fix
cd frontend
npm run build
```

### Deploy Pipeline Fails

**Missing secrets:**
- Add required secrets in repository settings
- Follow "Setup Deployment" above

**Build errors:**
- Check CI pipeline first (should pass before deploying)
- Review deployment logs in Actions tab

---

## 📝 Workflow Files

### `ci.yml`
```yaml
Triggers: Push to main/develop, PR to main
Jobs:
  - backend: Python 3.12, lint, test
  - frontend: Node.js 20, build
  - security: Secret scan
```

### `deploy.yml`
```yaml
Triggers: Manual only (can be enabled for push)
Jobs:
  - deploy-backend: Render deployment
  - deploy-frontend: Vercel deployment
```

---

## 🎯 Best Practices

### Before Pushing
1. Run tests locally
2. Check code quality
3. Ensure build succeeds

### For Deployment
1. Configure secrets first
2. Test manual deployment
3. Then enable auto-deploy

### Security
- Never commit `.env` files
- Keep secrets in GitHub Secrets
- Review security scan results

---

## 🆘 Need Help?

### CI Pipeline Issues
- Check workflow logs in Actions tab
- Run commands locally first
- Fix errors before pushing

### Deployment Issues
- Verify secrets are configured
- Check deployment service status (Render/Vercel)
- Review deployment logs

### Questions?
- Check GitHub Actions documentation
- Review workflow YAML files
- Check service documentation (Render/Vercel)

---

## 📚 Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Render Documentation](https://render.com/docs)
- [Vercel Documentation](https://vercel.com/docs)

---

**Current Status:**
- ✅ CI Pipeline: Active and running
- ⚠️ Deploy Pipeline: Manual trigger only (can be enabled when ready)
