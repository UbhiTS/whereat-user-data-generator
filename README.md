# WhereAt User Data Generator

A dummy data generator for the WhereAt CosmosDB database. This tool generates realistic user profiles, organizational hierarchies (managers and direct reports), and user photos.

## Features

- **User Profiles**: Generates complete user profiles with:
  - Display name, given name, surname
  - User principal name and email
  - Job title and office location
  - Business phones
  - Location details (city, state, country)
  - Metadata flags (hasDirectReports, hasPhoto, hasManager)

- **Organizational Hierarchy**: Automatically creates a realistic org structure:
  - 1 Executive at the top
  - ~10% Directors reporting to executives
  - ~30% Senior staff reporting to directors
  - ~60% Mid-level employees reporting to seniors

- **Manager Relationships**: Creates manager documents linking employees to their managers

- **Direct Reports**: Creates direct reports documents showing who reports to each manager

- **User Photos**: Generates placeholder photo data for each user

## Prerequisites

- Python 3.8+
- Azure CosmosDB account with the following containers:
  - `users` (partition key: `/userPrincipalName`)
  - `user-managers` (partition key: `/userPrincipalName`)
  - `user-direct-reports` (partition key: `/userPrincipalName`)
  - `user-photos` (partition key: `/userPrincipalName`)

## Installation

1. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```

2. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`

3. Install dependencies:
   ```bash
   pip install azure-cosmos faker
   ```

## Configuration

Update the connection details in `data_generator.py`:

```python
ENDPOINT = "https://your-cosmosdb.documents.azure.com:443/"
KEY = "your-cosmosdb-key"
DATABASE_NAME = "whereat-db"
```

## Usage

Run the generator:

```bash
python data_generator.py
```

When prompted, enter the number of users you want to generate.

### Example Output

```
============================================================
WhereAt CosmosDB Dummy Data Generator
============================================================

Enter the number of users to generate: 10

============================================================
Generating 10 users with organizational hierarchy...
============================================================

Distribution:
  - Executives: 1
  - Directors: 1
  - Senior: 3
  - Mid-level: 5

Saving users to CosmosDB...
  ✓ User: Jose Smith (VP Operations)
  ✓ User: Wesley Vasquez (Dir Sales DN)
  ...

Summary:
  - Users created: 10
  - Manager relationships: 9
  - Direct reports documents: 4
  - Photos created: 10
============================================================
```

## Data Structure

### Users Container
```json
{
  "id": "uuid",
  "displayName": "John Doe",
  "givenName": "John",
  "surname": "Doe",
  "userPrincipalName": "johnd@microsoft.com",
  "mail": "John.Doe@microsoft.com",
  "jobTitle": "Sr Solution Engineer",
  "officeLocation": "Home Office",
  "businessPhones": ["+1 (555) 1234567"],
  "mobilePhone": null,
  "preferredLanguage": null,
  "location": {
    "type": "business",
    "city": "Seattle",
    "state": "Washington",
    "countryOrRegion": "United States",
    "postalCode": "98101"
  },
  "hasDirectReports": false,
  "hasPhoto": true,
  "hasManager": true,
  "scrapedAt": "2026-01-22T21:57:14.362Z"
}
```

### User Managers Container
```json
{
  "id": "user-uuid",
  "userPrincipalName": "johnd@microsoft.com",
  "manager": {
    "id": "manager-uuid",
    "displayName": "Jane Smith",
    "userPrincipalName": "janes@microsoft.com",
    "mail": "Jane.Smith@microsoft.com",
    "jobTitle": "Dir Sol Eng Mgmt"
  },
  "updatedAt": "2026-01-22T21:57:14.553Z"
}
```

### User Direct Reports Container
```json
{
  "id": "manager-uuid",
  "userPrincipalName": "janes@microsoft.com",
  "directReports": [
    {
      "id": "report-uuid",
      "displayName": "John Doe",
      "userPrincipalName": "johnd@microsoft.com",
      "mail": "John.Doe@microsoft.com",
      "jobTitle": "Sr Solution Engineer"
    }
  ],
  "updatedAt": "2026-01-22T21:57:14.364Z"
}
```

### User Photos Container
```json
{
  "id": "user-uuid",
  "userPrincipalName": "johnd@microsoft.com",
  "photo": "data:image/jpeg;base64,...",
  "updatedAt": "2026-01-22T21:57:20.542Z"
}
```

## License

MIT
