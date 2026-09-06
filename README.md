# Clerk Webhook Service

FastAPI service that receives Clerk webhooks and syncs create/update events into MongoDB.

## Supported Events

- `user.created`
- `user.updated`
- `organization.created`
- `organization.updated`
- `organizationMembership.created`
- `organizationMembership.updated`
- `organizationMembership.deleted`

User events are upserted into the `users` collection. Organization events are upserted into the `organizations` collection. User and organization delete events are intentionally ignored for now.

Organization membership create/update events are upserted into the
`userOrganizationMemberships` collection. Membership delete events remove the
matching document using the membership's Clerk ID.

Clerk sends webhooks as HTTP `POST` requests with a payload containing `data`, `object`, `type`, `timestamp`, and `instance_id`. This service currently accepts the JSON payload directly and does not verify the Svix signature.

## Docker Config

Docker Compose loads runtime values from `.env`:

```bash
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster-host>/?appName=<app-name>
MONGODB_DATABASE=clerk_webhooks
```

Use the MongoDB connection string for the database where the `users` and `organizations` collections should be stored.

## Run With Docker

```bash
docker compose up --build
```

Expose the service publicly with your preferred tunnel or deployment platform, then configure Clerk to send webhooks to:

```text
POST https://your-domain.example/webhooks/clerk
```

Health check:

```text
GET /health
```

Interactive API docs:

```text
GET /docs
```
