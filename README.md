# WhereAt User Data Generator

A dummy data generator for the WhereAt CosmosDB database. This tool generates realistic user profiles, organizational hierarchies (managers and direct reports), and user photos with cartoon avatars.

## Features

- **User Profiles**: Generates complete user profiles with:
  - Display name, given name, surname
  - User principal name and email (configurable domain, default: `@contoso.com`)
  - Job title and office location
  - Business phones
  - Location details (city, state, country)
  - Metadata flags (hasDirectReports, hasPhoto, hasManager)

- **Organizational Hierarchy**: Automatically creates a realistic org structure:
  - 1 Executive at the top
  - ~2% Directors reporting to executives
  - ~5% Senior staff reporting to directors
  - ~92% Mid-level employees reporting to seniors
  - Configurable distribution percentages

- **Manager Relationships**: Creates manager documents linking employees to their managers

- **Direct Reports**: Creates direct reports documents showing who reports to each manager

- **User Photos**: Generates cartoon avatar photos using DiceBear API with multiple styles

- **Progress Indicators**: Visual progress bars during data generation

- **Org Tree Visualization**: Displays the full organizational tree after generation

- **Sample Lineage**: Shows a reporting chain from CEO to a mid-level team member

## Prerequisites

- Python 3.8+
- Azure CosmosDB account with the following containers:
  - `users` (partition key: `/userPrincipalName`)
  - `user-managers` (partition key: `/userPrincipalName`)
  - `user-direct-reports` (partition key: `/userPrincipalName`)
  - `user-photos` (partition key: `/userPrincipalName`)

## Installation

1. Clone the repository

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```

3. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. Copy the sample environment file:
   ```bash
   cp .env.sample .env
   ```

2. Update `.env` with your CosmosDB connection details:
   ```
   COSMOS_ENDPOINT=https://your-cosmosdb.documents.azure.com:443/
   COSMOS_KEY=your-cosmosdb-key
   COSMOS_DATABASE=whereat-db
   ```

## Usage

Run the generator:

```bash
python data_generator.py
```

You'll be prompted for:
1. **Number of users** to generate
2. **Distribution customization** (optional) - adjust executive/director/senior/mid percentages
3. **Email domain** (optional) - change from default `@contoso.com`

### Example Output

```
============================================================
WhereAt CosmosDB Dummy Data Generator
============================================================

Enter the number of users to generate: 100

Default distribution (1/2/5/92):
  - Executives: 1
  - Directors:  2
  - Senior:     5
  - Mid-level:  92

Customize distribution? (y/N): 

Email domain: @contoso.com
Change domain? (press Enter to keep, or type new domain): 

Clearing existing data from all containers...
  ✓ Deleted 100 items from users
  ✓ Deleted 99 items from user-managers
  ...

Saving 100 users to CosmosDB...
  [████████████████████████████░░] 93.0% (93/100) Users: John Smith
  ✓ Saved 100 users.

============================================================
ORGANIZATIONAL TREE
============================================================
...

============================================================
SAMPLE REPORTING CHAIN (CEO → Mid-Level)
Senior Manager with most mid-level reports: Sarah Johnson (18 reports)
============================================================

↓ [EXECUTIVE] John Smith
  Chief Executive Officer
  📧 jsmith@contoso.com

    ↓ [DIRECTOR] Michael Brown
      Director of Engineering
      📧 michael.brown@contoso.com

        ↓ [SENIOR] Sarah Johnson
          Senior Software Engineer
          📧 sjohnson@contoso.com

            ★ [MID] Emily Davis
              Software Engineer
              📧 emily.davis@contoso.com
```

## Data Structure

### Users Container
```json
{
  "id": "uuid",
  "displayName": "John Doe",
  "givenName": "John",
  "surname": "Doe",
  "userPrincipalName": "johnd@contoso.com",
  "mail": "John.Doe@contoso.com",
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
  "userPrincipalName": "johnd@contoso.com",
  "manager": {
    "id": "manager-uuid",
    "displayName": "Jane Smith",
    "userPrincipalName": "janes@contoso.com",
    "mail": "Jane.Smith@contoso.com",
    "jobTitle": "Dir Sol Eng Mgmt"
  },
  "updatedAt": "2026-01-22T21:57:14.553Z"
}
```

### User Direct Reports Container
```json
{
  "id": "manager-uuid",
  "userPrincipalName": "janes@contoso.com",
  "directReports": [
    {
      "id": "report-uuid",
      "displayName": "John Doe",
      "userPrincipalName": "johnd@contoso.com",
      "mail": "John.Doe@contoso.com",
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
  "userPrincipalName": "johnd@contoso.com",
  "photo": "data:image/jpeg;base64,...",
  "updatedAt": "2026-01-22T21:57:20.542Z"
}
```

## License

MIT
