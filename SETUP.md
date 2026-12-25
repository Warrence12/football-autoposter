# Football page autoposter: setup

## 1. AI keys (both optional)
- Groq (tried first): console.groq.com > API Keys.
- Gemini (backup): aistudio.google.com > Get API key.

With neither, or if both fail, posts use the plain templates in `fallbacks.py`.

## 2. Facebook Page token
1. developers.facebook.com > My Apps > Create app (choose the option for managing a Page).
2. Open Tools > Graph API Explorer. Select your app. Add permissions
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`. Generate the token and approve your Page.
3. Exchange it for a long-lived user token (Tools > Access Token Debugger > Extend).
4. In the Explorer, using that long token, run `me/accounts`. Copy your Page's `id` and `access_token`.
5. Switch the app to **Live** (needs a privacy policy URL). Posts from an app in Development mode
   are only visible to people with a role on the app.

## 3. GitHub
1. Create a new repository and upload everything in this folder, keeping `.github/workflows/post.yml`.
   A public repo has free Actions minutes. A private one has a monthly cap that this schedule can exceed.
2. Settings > Secrets and variables > Actions > add `GROQ_API_KEY`, `GEMINI_API_KEY`, `FB_PAGE_ID`, `FB_PAGE_TOKEN`.
3. Settings > Actions > General > Workflow permissions > Read and write.
4. Edit `config.py`: set PAGE_NAME.

Never put keys or tokens in any file.

## 4. Test
Actions > football-autoposter > Run workflow, with "Preview only" ticked. Download the `preview`
artifact and read the log. Then run once with it unticked and check the post from an account that
is NOT an admin of the Page or app.

## What gets posted
- News, trending topics, fixtures, results, fan debates: DAILY_TARGET per day.
- For top matches: predicted XI 2 to 7 hours before kick-off, confirmed XI in the last 90 minutes
  (only once ESPN publishes it). These are extra posts.

## Things that can break
- ESPN's feeds are undocumented and can change without notice.
- GitHub's schedule can run late, so a lineup may post later than expected.
- Read the Actions log if posts stop; an expired token or changed model name (AI errors are logged by key name) will show there.
