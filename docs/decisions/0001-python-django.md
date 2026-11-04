# 1. Use Python 3.14 and Django 5.2 LTS

**Status:** Accepted · **Date:** 2026-10-23

## Context
We need a web app with logins, three user roles, file uploads and a database, built in nine weeks by one lead developer and two members new to coding. Python is the language our team knows best. The app must meet WCAG 2.1 AA.

## Options considered
| Option | For | Against |
| --- | --- | --- |
| Django 5.2 LTS | Login, permissions, admin pages and database layer built in; security updates until April 2028 | Opinionated; we must learn its conventions |
| Flask | Lightweight; familiar from earlier projects | Login, roles and admin pages must be added by hand, which costs time |
| FastAPI with a React front end | Modern and fast | Two codebases, more JavaScript, and accessibility is harder to get right |

## Decision
Django 5.2 LTS on Python 3.14, using Django 5.2.8 or later, the first 5.2 release to support Python 3.14.

## Consequences
- Built-in protection against SQL injection, cross-site scripting and request forgery supports our security-by-design principles.
- Server-rendered pages are easier to make accessible.
- The team has to learn Django's way of structuring an app.