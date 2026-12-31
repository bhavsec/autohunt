# June 25, 2026

Source: [https://docs.dreadnode.io/release-notes/2026-06-25/](https://docs.dreadnode.io/release-notes/2026-06-25/)

<a id="_top"></a>

> Analytics query and notebook UX overhaul

[← All updates](../index.md)

Analytics query and notebook UX overhaul

3 improved1 fixed

A full web chat interface for project runtimes lands this week, alongside capability management and rich tool-call rendering.

<a id="improvements"></a>

## Improvements

- **Analytics query and notebook UX overhaul.** The analytics query and notebook pages now include empty states, a stats summary strip, loading skeletons, inline error banners, schema column insertion, and example query chips.
- **Web-security agent project memory.** The web-security agent now persists reconnaissance findings, gadgets, leads, defense bypasses, and discoveries across sessions using structured project memory.
- **Hide revealed media in tool results.** Revealed images in tool results and logged outputs can now be re-hidden — clicking Hide removes the image from view and frees the decoded blob from memory.

<a id="fixes"></a>

## Fixes

- **AIRT project overview crash on non-finite values.** The AIRT project overview no longer returns a 500 error for projects with a stale running assessment that produced NaN or Infinity values in its snapshot.
