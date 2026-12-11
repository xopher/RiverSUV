# RiverSUV — The SUV Edit

A mobile-friendly blind styling survey covering 41 SUV candidates. The survey hides model names and pricing while the reviewer chooses 👍 Yes, 😐 Neutral, or 👎 No.

## Publish with GitHub Pages

1. **GitHub Free users:** Switch the repository to **Public** under **Settings → General → Danger Zone → Change repository visibility**. GitHub Pages on GitHub Free requires a public repository. This also makes source code and vehicle catalog public.
2. Open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, **main**, **/(root)**, and click **Save**.
4. Once GitHub confirms deployment, the expected URL is **https://xopher.github.io/RiverSUV/**.

## Survey and results

Send the live Pages link to the reviewer. Her votes save automatically on her browser/device. When finished she can tap **Send my picks** or **Copy results link** to send the result URL by text. Opening that result URL reveals model names and vote groups; no backend, login, or database required. An uncompleted or skipped item remains *not rated*, not Neutral.

The results are encoded in the shared link: anyone with the link can see them. Nothing is sent to a server by the survey itself.

## Photos

Photos are referenced from third-party websites, and those links may change or stop loading. Before sharing with Danielle, check that every model loads correctly, and let the maintainer know if a photo is wrong or missing. The survey blocks voting on a missing photo rather than asking her to rate an unseen vehicle.

All survey code and the model-photo catalog live in `index.html`.
