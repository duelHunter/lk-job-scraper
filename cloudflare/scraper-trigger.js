// Cloudflare Worker "scraper-trigger": starts the GitHub Actions workflow "scrape" on a schedule,
// because GitHub's own cron is unreliable.
//
// Deployed by pasting this file into the Cloudflare dashboard (Workers & Pages -> scraper-trigger -> Edit code).
// Needs a secret named GITHUB_TOKEN: a fine-grained token for this repository with "Actions: Read and write".
// Cron trigger (UTC): 30 3,12 * * *   = 9:00 AM and 6:00 PM Sri Lanka time.
export default {
  async scheduled(event, env, ctx) {
    if (!env.GITHUB_TOKEN) throw new Error("GITHUB_TOKEN secret is missing");
    const res = await fetch(
      "https://api.github.com/repos/duelHunter/lk-job-scraper/actions/workflows/scrape.yml/dispatches",
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${env.GITHUB_TOKEN}`,
          Accept: "application/vnd.github+json",
          "X-GitHub-Api-Version": "2022-11-28",
          "User-Agent": "scraper-trigger",
        },
        body: JSON.stringify({ ref: "master" }),
      }
    );
    console.log(`GitHub answered ${res.status}`);
    if (res.status !== 204) {
      throw new Error(`GitHub returned ${res.status}: ${await res.text()}`);
    }
  },
};
