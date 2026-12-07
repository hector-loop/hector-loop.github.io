// Sends yesterday's visit summary from Cloudflare Web Analytics as an ntfy
// phone push, and writes it to digest-title.txt / digest-body.txt so the
// workflow can email it.
//
// Environment (GitHub Actions secrets):
//   CF_API_TOKEN   Cloudflare API token with "Account Analytics: Read"
//   CF_ACCOUNT_ID  Cloudflare account ID
//   NTFY_TOPIC     ntfy topic name (keep it long and random: anyone who knows it can read it)
//   DRY_RUN=1      print the message instead of sending it

import { writeFileSync } from "node:fs";

const TZ_OFFSET_HOURS = 8; // Taiwan
const SITE_URL = "https://hector-loop.github.io/";
const SITE_NAME = "hector-loop.github.io";
// Only count this site: one Cloudflare account can hold several Web Analytics sites.
const SITE_HOST = new URL(SITE_URL).host;

const env = name => {
  const value = process.env[name]?.trim();
  if (!value) throw new Error(`Missing ${name}`);
  return value;
};

function yesterdayRange(now = new Date()) {
  const local = new Date(now.getTime() + TZ_OFFSET_HOURS * 3600e3);
  local.setUTCDate(local.getUTCDate() - 1);
  const date = local.toISOString().slice(0, 10);
  const start = new Date(Date.parse(date + "T00:00:00Z") - TZ_OFFSET_HOURS * 3600e3);
  const end = new Date(start.getTime() + 24 * 3600e3);
  return { date, start: start.toISOString(), end: end.toISOString() };
}

const QUERY = `
query Digest($account: string!, $host: string!, $start: Time!, $end: Time!) {
  viewer {
    accounts(filter: { accountTag: $account }) {
      total: rumPageloadEventsAdaptiveGroups(limit: 1, filter: { requestHost: $host, datetime_geq: $start, datetime_lt: $end }) {
        count
        sum { visits }
      }
      countries: rumPageloadEventsAdaptiveGroups(limit: 5, orderBy: [count_DESC], filter: { requestHost: $host, datetime_geq: $start, datetime_lt: $end }) {
        count
        dimensions { countryName }
      }
      referrers: rumPageloadEventsAdaptiveGroups(limit: 5, orderBy: [count_DESC], filter: { requestHost: $host, datetime_geq: $start, datetime_lt: $end }) {
        count
        dimensions { refererHost }
      }
    }
  }
}`;

async function fetchStats(range) {
  const response = await fetch("https://api.cloudflare.com/client/v4/graphql", {
    method: "POST",
    headers: { Authorization: "Bearer " + env("CF_API_TOKEN"), "Content-Type": "application/json" },
    body: JSON.stringify({ query: QUERY, variables: { account: env("CF_ACCOUNT_ID"), host: SITE_HOST, start: range.start, end: range.end } }),
  });
  const body = await response.json();
  if (!response.ok || body.errors?.length) {
    throw new Error("Cloudflare query failed: " + JSON.stringify(body.errors || body));
  }
  const account = body.data.viewer.accounts[0];
  if (!account) throw new Error("No Cloudflare account matches CF_ACCOUNT_ID");
  return account;
}

const regionName = new Intl.DisplayNames(["zh-Hant"], { type: "region" });
function country(code) {
  if (!code || code === "XX") return "未知";
  try { return regionName.of(code) || code; } catch { return code; }
}

function buildMessage(range, stats) {
  const pageviews = stats.total[0]?.count ?? 0;
  const visits = stats.total[0]?.sum?.visits ?? 0;
  const title = `${SITE_NAME} 每日摘要｜${range.date}`;
  if (!pageviews) return { title, message: `${range.date}（台灣時間）沒有人造訪網站。\n\n${SITE_URL}` };

  const lines = [`${range.date}（台灣時間）`, `造訪 ${visits} 次，頁面瀏覽 ${pageviews} 次`];
  const countries = stats.countries.filter(row => row.count);
  if (countries.length) {
    lines.push("", "來自哪裡：");
    for (const row of countries) lines.push(`・${country(row.dimensions.countryName)} ${row.count}`);
  }
  const referrers = stats.referrers.filter(row => row.count && row.dimensions.refererHost);
  if (referrers.length) {
    lines.push("", "從哪裡連過來：");
    for (const row of referrers) lines.push(`・${row.dimensions.refererHost} ${row.count}`);
  }
  lines.push("", "詳細數據請看 Cloudflare Web Analytics。");
  return { title, message: lines.join("\n") };
}

async function send({ title, message }) {
  const payload = { topic: env("NTFY_TOPIC"), title, message, tags: ["bar_chart"], click: SITE_URL };
  const response = await fetch("https://ntfy.sh/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(`ntfy failed: ${response.status} ${await response.text()}`);
}

const range = yesterdayRange();
const digest = buildMessage(range, await fetchStats(range));
writeFileSync("digest-title.txt", digest.title);
writeFileSync("digest-body.txt", digest.message);
if (process.env.DRY_RUN === "1") console.log(digest.title + "\n\n" + digest.message);
else {
  await send(digest);
  console.log("Sent digest for " + range.date);
}
