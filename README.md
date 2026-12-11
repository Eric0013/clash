# Clash AI Card Battle — GitHub Pages

This project packages the Pygame game for browsers with Pygbag (WebAssembly).

## Publish

1. Create a **public** GitHub repository (for example `clash-ai-game`).
2. Upload all files in this folder to the repository's `main` branch. Keep `.github/workflows/deploy.yml` in place.
3. In the repository, open **Settings → Actions → General → Workflow permissions** and allow the workflow to deploy Pages if GitHub asks for it.
4. Open **Settings → Pages**. Set the source to **GitHub Actions**.
5. Open **Actions**, wait for **Build and deploy Clash AI game** to finish successfully.
6. The deployed site URL will appear in the deployment job, usually `https://YOUR-USERNAME.github.io/clash-ai-game/`.

## Test locally (Windows PowerShell)

```powershell
py -m pip install --upgrade pygbag
py -m pygbag .
```

Then open `http://localhost:8000`.

The browser build requires Pygbag-compatible `pygame-ce` and WebAssembly-compatible NumPy. First browser load can take longer while the runtime is downloaded. Player saves and trained model files are browser-local; they are not synchronized between different devices.
