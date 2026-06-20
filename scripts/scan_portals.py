from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

SUPPORTED_ATS = {"lever", "greenhouse", "ashby"}


@dataclass
class ScanSummary:
    scanned_companies: int = 0
    jobs_discovered: int = 0
    jobs_written: int = 0
    jobs_skipped_duplicates: int = 0
    errors: int = 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scan public ATS portals into local markdown files."
    )
    parser.add_argument("--workspace", required=True, help="Path to the workspace to scan into.")
    return parser.parse_args(argv)


def load_yaml_file(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected mapping in {path}")
    return data


def load_profile_filters(workspace: Path) -> tuple[list[str], list[str]]:
    profile_path = workspace / "profile.yml"
    if not profile_path.exists():
        return [], []

    profile = load_yaml_file(profile_path)
    titles = [str(item).strip() for item in profile.get("target_titles", []) if str(item).strip()]
    locations = [
        str(item).strip() for item in profile.get("target_locations", []) if str(item).strip()
    ]
    return titles, locations


def fetch_json(url: str) -> Any:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "career-agent-lite/0.1",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        payload = response.read().decode(charset)
    return json.loads(payload)


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def slugify(value: str) -> str:
    lowered = value.lower()
    lowered = re.sub(r"[^a-z0-9]+", "-", lowered)
    return lowered.strip("-") or "item"


def make_job_filename(company: str, title: str, raw_id: str) -> str:
    return f"{slugify(company)}-{slugify(title)}-{slugify(raw_id)}.md"


def matches_filters(
    job: dict[str, str], target_titles: list[str], target_locations: list[str]
) -> bool:
    title = job["title"].lower()
    location = job["location"].lower()

    title_match = True
    location_match = True

    if target_titles:
        title_match = any(filter_value.lower() in title for filter_value in target_titles)
    if target_locations:
        location_match = any(filter_value.lower() in location for filter_value in target_locations)

    return title_match and location_match


def format_job_markdown(job: dict[str, str]) -> str:
    discovered_at = datetime.now(UTC).isoformat()
    return "\n".join(
        [
            f"company: {job['company']}",
            f"title: {job['title']}",
            f"location: {job['location']}",
            f"url: {job['url']}",
            f"ats: {job['ats']}",
            f"raw_id: {job['raw_id']}",
            f"discovered_at: {discovered_at}",
            "",
            "## Description",
            "",
            job["description"] or "No description returned by the ATS endpoint.",
            "",
        ]
    )


def lever_url(slug: str) -> str:
    return f"https://api.lever.co/v0/postings/{urllib.parse.quote(slug)}?mode=json"


def greenhouse_url(slug: str) -> str:
    return f"https://boards-api.greenhouse.io/v1/boards/{urllib.parse.quote(slug)}/jobs"


def ashby_url(slug: str) -> str:
    return f"https://jobs.ashbyhq.com/api/non-user-graphql?organizationHostedJobsPageName={urllib.parse.quote(slug)}"


def normalize_lever(company: str, payload: list[dict[str, Any]]) -> list[dict[str, str]]:
    jobs = []
    for item in payload:
        jobs.append(
            {
                "company": company,
                "title": normalize_text(str(item.get("text", ""))),
                "location": normalize_text(str((item.get("categories") or {}).get("location", ""))),
                "url": str(item.get("hostedUrl") or ""),
                "ats": "lever",
                "raw_id": str(item.get("id") or ""),
                "description": str(item.get("descriptionPlain") or item.get("description") or ""),
            }
        )
    return jobs


def normalize_greenhouse(company: str, payload: dict[str, Any]) -> list[dict[str, str]]:
    jobs = []
    for item in payload.get("jobs", []):
        location_data = item.get("location") or {}
        jobs.append(
            {
                "company": company,
                "title": normalize_text(str(item.get("title", ""))),
                "location": normalize_text(str(location_data.get("name", ""))),
                "url": str(item.get("absolute_url") or ""),
                "ats": "greenhouse",
                "raw_id": str(item.get("id") or ""),
                "description": str(item.get("content") or ""),
            }
        )
    return jobs


def normalize_ashby(company: str, payload: dict[str, Any]) -> list[dict[str, str]]:
    jobs = []
    data = payload.get("jobs") or payload.get("data") or {}
    listings = data.get("jobPostings") or data.get("jobs") or []
    for item in listings:
        title = item.get("title") or item.get("jobTitle") or ""
        location_parts = []
        location_data = item.get("location") or {}
        for key in ("name", "locationName"):
            if location_data.get(key):
                location_parts.append(str(location_data[key]))
        if not location_parts and item.get("locationName"):
            location_parts.append(str(item["locationName"]))
        jobs.append(
            {
                "company": company,
                "title": normalize_text(str(title)),
                "location": normalize_text(", ".join(location_parts)),
                "url": str(item.get("jobUrl") or item.get("absoluteUrl") or item.get("url") or ""),
                "ats": "ashby",
                "raw_id": str(item.get("id") or item.get("_id") or title),
                "description": str(item.get("description") or item.get("descriptionHtml") or ""),
            }
        )
    return jobs


def fetch_company_jobs(company: dict[str, Any]) -> list[dict[str, str]]:
    ats = str(company.get("ats", "")).lower()
    slug = str(company.get("slug", "")).strip()
    name = str(company.get("name", "")).strip() or slug

    if ats not in SUPPORTED_ATS:
        raise ValueError(f"Unsupported ATS: {ats}")
    if not slug:
        raise ValueError("Missing portal slug")

    if ats == "lever":
        return normalize_lever(name, fetch_json(lever_url(slug)))
    if ats == "greenhouse":
        return normalize_greenhouse(name, fetch_json(greenhouse_url(slug)))
    return normalize_ashby(name, fetch_json(ashby_url(slug)))


def write_jobs(
    workspace: Path,
    jobs: list[dict[str, str]],
    target_titles: list[str],
    target_locations: list[str],
) -> tuple[int, int]:
    inbox = workspace / "jobs" / "inbox"
    written = 0
    skipped_duplicates = 0

    for job in jobs:
        if not matches_filters(job, target_titles, target_locations):
            continue

        filename = make_job_filename(job["company"], job["title"], job["raw_id"])
        destination = inbox / filename
        if destination.exists():
            skipped_duplicates += 1
            continue

        destination.write_text(format_job_markdown(job), encoding="utf-8")
        written += 1

    return written, skipped_duplicates


def build_summary_lines(summary: ScanSummary) -> list[str]:
    return [
        f"Scanned companies: {summary.scanned_companies}",
        f"Jobs discovered: {summary.jobs_discovered}",
        f"Jobs written: {summary.jobs_written}",
        f"Jobs skipped as duplicates: {summary.jobs_skipped_duplicates}",
        f"Errors: {summary.errors}",
    ]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    portals = load_yaml_file(workspace / "portals.yml")
    companies = portals.get("companies", [])
    target_titles, target_locations = load_profile_filters(workspace)
    summary = ScanSummary()

    for company in companies:
        if not company.get("enabled", False):
            continue

        summary.scanned_companies += 1
        try:
            jobs = fetch_company_jobs(company)
            summary.jobs_discovered += len(jobs)
            written, skipped_duplicates = write_jobs(
                workspace=workspace,
                jobs=jobs,
                target_titles=target_titles,
                target_locations=target_locations,
            )
            summary.jobs_written += written
            summary.jobs_skipped_duplicates += skipped_duplicates
        except (ValueError, urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            summary.errors += 1
            print(f"Error scanning {company.get('name', '<unknown>')}: {exc}", file=sys.stderr)

    print("\n".join(build_summary_lines(summary)))
    return 1 if summary.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
