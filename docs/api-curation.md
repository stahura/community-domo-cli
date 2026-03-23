# API Curation Matrix

This CLI is locked to a strict minimal endpoint set.

Safety constraints:

- no `DELETE` endpoints
- no generic passthrough command (`raw` removed)
- mutating commands require confirmation (`--yes` to skip prompt)

## Locked Endpoint Inventory


| Group       | Command           | Endpoint                                                           | Utility | Mutating Risk      | Stability    |
| ----------- | ----------------- | ------------------------------------------------------------------ | ------- | ------------------ | ------------ |
| datasets    | `list`            | `GET /data/v3/datasources`                                         | high    | read-only          | stable       |
| datasets    | `schema`          | `GET /query/v1/datasources/{id}/schema/indexed?includeHidden=true` | high    | read-only          | stable       |
| datasets    | `sql`             | `POST /query/v1/execute/{id}`                                      | high    | read-only          | stable       |
| appdb       | `collections`     | `GET /datastores/v1/collections`                                   | high    | read-only          | stable       |
| appdb       | `collection-get`  | `GET /datastores/v1/collections/{id}`                              | high    | read-only          | stable       |
| appdb       | `document-create` | `POST /datastores/v1/collections/{collectionId}/documents`         | medium  | safe mutating      | likely churn |
| code-engine | `get-package`     | `GET /codeengine/v2/packages/{id}?parts=functions`                 | high    | read-only          | likely churn |
| code-engine | `create-package`  | `POST /codeengine/v2/packages`                                     | medium  | sensitive mutating | likely churn |
| code-engine | `update-version`  | `PUT /codeengine/v2/packages/{id}/versions/{version}`              | medium  | sensitive mutating | likely churn |
| workflows   | `get`             | `GET /workflow/v1/models/{id}?parts=users`                         | medium  | read-only          | stable       |
| filesets    | `get`             | `GET /files/v1/filesets/{id}`                                      | high    | read-only          | stable       |
| filesets    | `file-get`        | `GET /files/v1/filesets/{filesetId}/files/{fileId}`                | high    | read-only          | stable       |
| filesets    | `upload`          | `POST /files/v1/filesets/{id}/files`                               | medium  | sensitive mutating | likely churn |
| filesets    | `download`        | `GET /files/v1/filesets/{filesetId}/files/{fileId}/download`       | high    | read-only          | stable       |


## Explicitly Excluded

- all users, dataflows, pdp, pages, app-studio, and cards commands
- all non-listed dataset/appdb/workflow/filesets operations
- all delete operations across every domain

