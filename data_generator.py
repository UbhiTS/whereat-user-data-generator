"""
Dummy Data Generator for WhereAt CosmosDB
Generates user profiles, managers, direct reports, and user photos.
"""

import os
import uuid
import random
import base64
import requests
import sys
from datetime import datetime, timezone
from azure.cosmos import CosmosClient, PartitionKey
from faker import Faker
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# CosmosDB connection details from environment
ENDPOINT = os.getenv("COSMOS_ENDPOINT")
KEY = os.getenv("COSMOS_KEY")
DATABASE_NAME = os.getenv("COSMOS_DATABASE", "whereat-db")

# Validate required environment variables
if not ENDPOINT or not KEY:
    raise ValueError("Missing required environment variables. Please set COSMOS_ENDPOINT and COSMOS_KEY in .env file.")

# Container names
USERS_CONTAINER = "users"
USER_MANAGERS_CONTAINER = "user-managers"
USER_DIRECT_REPORTS_CONTAINER = "user-direct-reports"
USER_PHOTOS_CONTAINER = "user-photos"

# Job titles for different levels
JOB_TITLES = {
    "executive": ["VP Sales", "VP Engineering", "VP Operations", "Chief Technology Officer", "Chief Revenue Officer"],
    "director": ["Dir Sales DN", "Dir Sol Eng Mgmt", "Dir Specialist Mgmt", "Dir Engineering", "Dir Operations"],
    "senior": ["Prin Sol Engineer", "Sr Solution Engineer", "Solution Expert", "Sr Software Engineer", "Prin Software Engineer"],
    "mid": ["Solution Engineer", "Software Engineer", "Cloud Solution Architect", "Technical Specialist"],
}

# Office locations
OFFICE_LOCATIONS = [
    "Home Office",
    "SVC/220.CA",
    "SANFRAN-555 CAL/Mobile",
    "NYC-1 TIMES SQUARE/7",
    "SEA-COMMONS/23",
    "BOS-75 STATE ST/5",
    "ATL-3475 LENOX/12",
]

# US Cities and States
LOCATIONS = [
    {"city": "Mountain View", "state": "California", "postalCode": "94043"},
    {"city": "San Francisco", "state": "California", "postalCode": "94105"},
    {"city": "Seattle", "state": "Washington", "postalCode": "98101"},
    {"city": "Phoenix", "state": "Arizona", "postalCode": "85041"},
    {"city": "New York", "state": "New York", "postalCode": "10001"},
    {"city": "Boston", "state": "Massachusetts", "postalCode": "02101"},
    {"city": "Atlanta", "state": "Georgia", "postalCode": "30301"},
    {"city": "Denver", "state": "Colorado", "postalCode": "80201"},
    {"city": "Austin", "state": "Texas", "postalCode": "78701"},
    {"city": "Chicago", "state": "Illinois", "postalCode": "60601"},
]


class DataGenerator:
    """Generator for dummy user data in CosmosDB."""

    def __init__(self, email_domain: str = "contoso.com"):
        self.fake = Faker()
        self.email_domain = email_domain
        self.client = CosmosClient(ENDPOINT, KEY)
        self.database = self.client.get_database_client(DATABASE_NAME)
        
        # Get container clients
        self.users_container = self.database.get_container_client(USERS_CONTAINER)
        self.managers_container = self.database.get_container_client(USER_MANAGERS_CONTAINER)
        self.direct_reports_container = self.database.get_container_client(USER_DIRECT_REPORTS_CONTAINER)
        self.photos_container = self.database.get_container_client(USER_PHOTOS_CONTAINER)
        
        # Store generated users for relationship building
        self.generated_users = []
    
    def _print_progress(self, current: int, total: int, item_name: str = ""):
        """Print a progress bar with current item info."""
        bar_length = 30
        progress = current / total
        filled = int(bar_length * progress)
        bar = "█" * filled + "░" * (bar_length - filled)
        percent = progress * 100
        
        # Truncate item name if too long
        display_name = item_name[:40] if item_name else ""
        
        # Use carriage return to overwrite the line
        sys.stdout.write(f"\r  [{bar}] {percent:5.1f}% ({current}/{total}) {display_name:<45}")
        sys.stdout.flush()
    
    def clear_all_data(self):
        """Clear all data from all containers."""
        print("Clearing existing data from all containers...")
        
        containers = [
            (self.users_container, "users"),
            (self.managers_container, "user-managers"),
            (self.direct_reports_container, "user-direct-reports"),
            (self.photos_container, "user-photos"),
        ]
        
        total_deleted = 0
        for container, name in containers:
            deleted = 0
            try:
                # Query all items
                items = list(container.query_items(
                    query="SELECT c.id, c.userPrincipalName FROM c",
                    enable_cross_partition_query=True
                ))
                for item in items:
                    try:
                        container.delete_item(item=item["id"], partition_key=item["userPrincipalName"])
                        deleted += 1
                    except Exception as e:
                        print(f"  ✗ Error deleting item from {name}: {e}")
                print(f"  ✓ Cleared {deleted} items from {name}")
                total_deleted += deleted
            except Exception as e:
                print(f"  ✗ Error querying {name}: {e}")
        
        print(f"\nCleared {total_deleted} total items.\n")
        
    def generate_phone_number(self):
        """Generate a US phone number."""
        area_code = random.randint(200, 999)
        prefix = random.randint(200, 999)
        line = random.randint(1000, 9999)
        return f"+1 ({area_code}) {prefix}{line}"
    
    def generate_upn(self, given_name, surname):
        """Generate a user principal name."""
        # Various formats like the real data
        formats = [
            f"{given_name.lower()}{surname.lower()[:1]}@{self.email_domain}",
            f"{given_name.lower()[:1]}{surname.lower()}@{self.email_domain}",
            f"{given_name.lower()}.{surname.lower()}@{self.email_domain}",
            f"{given_name.lower()}{surname.lower()}@{self.email_domain}",
        ]
        return random.choice(formats)
    
    def generate_email(self, given_name, surname, upn):
        """Generate an email address."""
        formats = [
            upn,
            f"{given_name}.{surname}@{self.email_domain}",
            f"{given_name.lower()}.{surname.lower()}@{self.email_domain}",
        ]
        return random.choice(formats)
    
    def generate_base64_photo(self, seed_name):
        """Generate a cartoon avatar using DiceBear API."""
        # DiceBear avatar styles: adventurer, avataaars, big-ears, bottts, croodles, fun-emoji, lorelei, micah, miniavs, open-peeps, personas, pixel-art
        styles = ["adventurer", "avataaars", "big-ears", "lorelei", "micah", "open-peeps", "personas"]
        style = random.choice(styles)
        
        # Use the person's name as seed for consistent avatar
        seed = seed_name.replace(" ", "-")
        
        # Fetch SVG from DiceBear API
        url = f"https://api.dicebear.com/7.x/{style}/svg?seed={seed}&size=200"
        
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                svg_content = response.content
                return f"data:image/svg+xml;base64,{base64.b64encode(svg_content).decode()}"
        except Exception as e:
            print(f"    ⚠ Failed to fetch avatar for {seed_name}: {e}")
        
        # Fallback to a simple colored placeholder if API fails
        return self._generate_fallback_avatar(seed_name)
    
    def _generate_fallback_avatar(self, name):
        """Generate a simple SVG avatar with initials as fallback."""
        initials = "".join([n[0].upper() for n in name.split()[:2]])
        # Generate a color based on the name
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD", "#98D8C8", "#F7DC6F", "#BB8FCE", "#85C1E9"]
        color = colors[sum(ord(c) for c in name) % len(colors)]
        
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 200 200">
            <rect width="200" height="200" fill="{color}"/>
            <text x="100" y="115" font-family="Arial, sans-serif" font-size="80" font-weight="bold" fill="white" text-anchor="middle">{initials}</text>
        </svg>'''
        return f"data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"
    
    def generate_user(self, level="mid", manager_id=None):
        """Generate a user document."""
        user_id = str(uuid.uuid4())
        given_name = self.fake.first_name()
        surname = self.fake.last_name()
        upn = self.generate_upn(given_name, surname)
        email = self.generate_email(given_name, surname, upn)
        location = random.choice(LOCATIONS)
        office_location = random.choice(OFFICE_LOCATIONS)
        job_title = random.choice(JOB_TITLES[level])
        
        # Determine if has phone
        has_phone = random.choice([True, False, False])  # 33% chance
        business_phones = [self.generate_phone_number()] if has_phone else []
        
        user = {
            "id": user_id,
            "displayName": f"{given_name} {surname}",
            "givenName": given_name,
            "surname": surname,
            "userPrincipalName": upn,
            "mail": email,
            "jobTitle": job_title,
            "officeLocation": office_location,
            "businessPhones": business_phones,
            "mobilePhone": None,
            "preferredLanguage": None,
            "location": {
                "type": "business",
                "street": None,
                "city": location["city"],
                "state": location["state"],
                "countryOrRegion": "United States",
                "postalCode": location["postalCode"],
                "officeLocation": office_location
            },
            "hasDirectReports": level in ["executive", "director"],
            "hasPhoto": True,
            "hasManager": manager_id is not None,
            "scrapedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "_level": level,  # Internal tracking, removed before saving
            "_manager_id": manager_id  # Internal tracking, removed before saving
        }
        
        return user
    
    def create_manager_document(self, user, manager):
        """Create a manager relationship document."""
        return {
            "id": user["id"],
            "userPrincipalName": user["userPrincipalName"],
            "manager": {
                "id": manager["id"],
                "displayName": manager["displayName"],
                "givenName": manager["givenName"],
                "surname": manager["surname"],
                "userPrincipalName": manager["userPrincipalName"],
                "mail": manager["mail"],
                "jobTitle": manager["jobTitle"],
                "officeLocation": manager["officeLocation"],
                "businessPhones": manager["businessPhones"],
                "mobilePhone": manager["mobilePhone"]
            },
            "updatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        }
    
    def create_direct_reports_document(self, manager, direct_reports):
        """Create a direct reports document."""
        return {
            "id": manager["id"],
            "userPrincipalName": manager["userPrincipalName"],
            "directReports": [
                {
                    "id": dr["id"],
                    "displayName": dr["displayName"],
                    "userPrincipalName": dr["userPrincipalName"],
                    "mail": dr["mail"],
                    "jobTitle": dr["jobTitle"]
                }
                for dr in direct_reports
            ],
            "updatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        }
    
    def create_photo_document(self, user):
        """Create a photo document."""
        return {
            "id": user["id"],
            "userPrincipalName": user["userPrincipalName"],
            "photo": self.generate_base64_photo(user["displayName"]),
            "updatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        }
    
    def generate_organization(self, num_users, pct_directors=4, pct_seniors=20, pct_mid=75):
        """
        Generate an organizational hierarchy.
        Structure:
        - 1 Executive (top)
        - pct_directors% Directors (report to executive)
        - pct_seniors% Senior (report to directors)
        - pct_mid% Mid-level (report to seniors)
        
        Default split: 1/4/20/75 (exec/dir/senior/mid)
        """
        if num_users < 1:
            print("Need at least 1 user to generate.")
            return
        
        # Clear existing data first
        self.clear_all_data()
        
        print(f"{'='*60}")
        print(f"Generating {num_users} users with organizational hierarchy...")
        print(f"{'='*60}\n")
        
        # Calculate distribution based on percentages
        num_executives = 1
        remaining = num_users - num_executives
        
        # Calculate based on percentages of remaining users
        total_pct = pct_directors + pct_seniors + pct_mid
        num_directors = max(1, int(remaining * pct_directors / total_pct)) if remaining > 0 else 0
        num_seniors = max(1, int(remaining * pct_seniors / total_pct)) if remaining > 1 else 0
        num_mid = remaining - num_directors - num_seniors
        
        # Ensure we don't go negative
        if num_mid < 0:
            num_mid = 0
            num_seniors = remaining - num_directors
            if num_seniors < 0:
                num_seniors = 0
                num_directors = remaining
        
        print(f"Distribution:")
        print(f"  - Executives: {num_executives}")
        print(f"  - Directors: {num_directors}")
        print(f"  - Senior: {num_seniors}")
        print(f"  - Mid-level: {num_mid}")
        print()
        
        all_users = []
        executives = []
        directors = []
        seniors = []
        mid_levels = []
        
        # Generate executives (no manager)
        for _ in range(num_executives):
            user = self.generate_user(level="executive")
            executives.append(user)
            all_users.append(user)
        
        # Generate directors (report to executives)
        for _ in range(num_directors):
            manager = random.choice(executives)
            user = self.generate_user(level="director", manager_id=manager["id"])
            directors.append(user)
            all_users.append(user)
        
        # Generate seniors (report to directors)
        managers_for_seniors = directors if directors else executives
        for _ in range(num_seniors):
            manager = random.choice(managers_for_seniors)
            user = self.generate_user(level="senior", manager_id=manager["id"])
            seniors.append(user)
            all_users.append(user)
        
        # Generate mid-level (report to seniors or directors)
        managers_for_mid = seniors if seniors else managers_for_seniors
        for _ in range(num_mid):
            manager = random.choice(managers_for_mid)
            user = self.generate_user(level="mid", manager_id=manager["id"])
            mid_levels.append(user)
            all_users.append(user)
        
        self.generated_users = all_users
        
        # Build relationship maps
        manager_map = {}  # user_id -> manager
        direct_reports_map = {}  # manager_id -> [direct_reports]
        
        for user in all_users:
            manager_id = user.get("_manager_id")
            if manager_id:
                # Find manager
                manager = next((u for u in all_users if u["id"] == manager_id), None)
                if manager:
                    manager_map[user["id"]] = manager
                    if manager_id not in direct_reports_map:
                        direct_reports_map[manager_id] = []
                    direct_reports_map[manager_id].append(user)
        
        # Update hasDirectReports flag
        for user in all_users:
            user["hasDirectReports"] = user["id"] in direct_reports_map
        
        # Save to CosmosDB
        total_users = len(all_users)
        print(f"Saving {total_users} users to CosmosDB...")
        users_saved = 0
        for i, user in enumerate(all_users, 1):
            # Remove internal tracking fields
            user_to_save = {k: v for k, v in user.items() if not k.startswith("_")}
            try:
                self.users_container.upsert_item(user_to_save)
                users_saved += 1
                self._print_progress(i, total_users, f"Users: {user['displayName'][:30]}")
            except Exception as e:
                print(f"\n  ✗ Error saving user {user['displayName']}: {e}")
        
        print(f"\n  ✓ Saved {users_saved} users.\n")
        
        # Save manager relationships
        total_managers = len(manager_map)
        print(f"Saving {total_managers} manager relationships...")
        managers_saved = 0
        for i, (user_id, manager) in enumerate(manager_map.items(), 1):
            user = next(u for u in all_users if u["id"] == user_id)
            manager_doc = self.create_manager_document(user, manager)
            try:
                self.managers_container.upsert_item(manager_doc)
                managers_saved += 1
                self._print_progress(i, total_managers, f"Manager: {user['displayName'][:20]} -> {manager['displayName'][:20]}")
            except Exception as e:
                print(f"\n  ✗ Error saving manager relationship: {e}")
        
        print(f"\n  ✓ Saved {managers_saved} manager relationships.\n")
        
        # Save direct reports
        total_dr = len(direct_reports_map)
        print(f"Saving {total_dr} direct reports documents...")
        dr_saved = 0
        for i, (manager_id, reports) in enumerate(direct_reports_map.items(), 1):
            manager = next(u for u in all_users if u["id"] == manager_id)
            dr_doc = self.create_direct_reports_document(manager, reports)
            try:
                self.direct_reports_container.upsert_item(dr_doc)
                dr_saved += 1
                self._print_progress(i, total_dr, f"Direct reports: {manager['displayName'][:25]} ({len(reports)})")
            except Exception as e:
                print(f"\n  ✗ Error saving direct reports: {e}")
        
        print(f"\n  ✓ Saved {dr_saved} direct reports documents.\n")
        
        # Save photos
        total_photos = len(all_users)
        print(f"Saving {total_photos} user photos...")
        photos_saved = 0
        for i, user in enumerate(all_users, 1):
            photo_doc = self.create_photo_document(user)
            try:
                self.photos_container.upsert_item(photo_doc)
                photos_saved += 1
                self._print_progress(i, total_photos, f"Photo: {user['displayName'][:35]}")
            except Exception as e:
                print(f"\n  ✗ Error saving photo for {user['displayName']}: {e}")
        
        print(f"\n  ✓ Saved {photos_saved} photos.\n")
        
        print(f"{'='*60}")
        print("Generation complete!")
        print(f"{'='*60}")
        print(f"Summary:")
        print(f"  - Users created: {users_saved}")
        print(f"  - Manager relationships: {managers_saved}")
        print(f"  - Direct reports documents: {dr_saved}")
        print(f"  - Photos created: {photos_saved}")
        print(f"{'='*60}\n")
        
        # Print org tree and top user
        self.print_org_tree(executives, direct_reports_map)
        
        # Print sample lineage from CEO to mid-level
        self.print_lineage(all_users, manager_map, direct_reports_map)
    
    def print_org_tree(self, executives, direct_reports_map):
        """Print the organizational tree structure."""
        print(f"{'='*60}")
        print("ORGANIZATIONAL TREE")
        print(f"{'='*60}\n")
        
        if not executives:
            print("No executives found.")
            return
        
        top_user = executives[0]
        print(f"TOP USER: {top_user['userPrincipalName']}")
        print(f"{'='*60}\n")
        
        def print_tree(user, prefix="", is_last=True):
            """Recursively print the tree."""
            connector = "└── " if is_last else "├── "
            print(f"{prefix}{connector}{user['displayName']} ({user['jobTitle']})")
            print(f"{prefix}{'    ' if is_last else '│   '}    📧 {user['userPrincipalName']}")
            
            # Get direct reports for this user
            reports = direct_reports_map.get(user["id"], [])
            for i, report in enumerate(reports):
                is_last_report = (i == len(reports) - 1)
                new_prefix = prefix + ("    " if is_last else "│   ")
                print_tree(report, new_prefix, is_last_report)
        
        # Print from each executive
        for i, exec_user in enumerate(executives):
            is_last_exec = (i == len(executives) - 1)
            print_tree(exec_user, "", is_last_exec)
        
        print()
    
    def print_lineage(self, all_users, manager_map, direct_reports_map):
        """
        Print the lineage from CEO to a mid-level team member.
        The mid-level member is selected from the senior manager with the most mid-level reports.
        """
        # Find mid-level users
        mid_level_users = [u for u in all_users if u.get("_level") == "mid"]
        if not mid_level_users:
            print("No mid-level users found.")
            return
        
        # Find senior managers and count their mid-level reports
        senior_users = [u for u in all_users if u.get("_level") == "senior"]
        if not senior_users:
            print("No senior managers found.")
            return
        
        # Count mid-level reports for each senior
        senior_mid_counts = {}
        for senior in senior_users:
            reports = direct_reports_map.get(senior["id"], [])
            mid_reports = [r for r in reports if r.get("_level") == "mid"]
            senior_mid_counts[senior["id"]] = {
                "senior": senior,
                "mid_reports": mid_reports,
                "count": len(mid_reports)
            }
        
        # Find the senior with the most mid-level reports
        if not senior_mid_counts:
            print("No senior managers with mid-level reports found.")
            return
        
        busiest_senior_data = max(senior_mid_counts.values(), key=lambda x: x["count"])
        busiest_senior = busiest_senior_data["senior"]
        mid_reports = busiest_senior_data["mid_reports"]
        
        if not mid_reports:
            print("No mid-level reports found for any senior manager.")
            return
        
        # Pick one mid-level member (first one from the busiest senior's reports)
        selected_mid = mid_reports[0]
        
        # Build the chain from mid-level up to CEO
        chain = [selected_mid]
        current_user = selected_mid
        
        while current_user["id"] in manager_map:
            manager = manager_map[current_user["id"]]
            chain.insert(0, manager)
            current_user = manager
        
        # Print the lineage
        print(f"{'='*60}")
        print("SAMPLE REPORTING CHAIN (CEO → Mid-Level)")
        print(f"Senior Manager with most mid-level reports: {busiest_senior['displayName']} ({busiest_senior_data['count']} reports)")
        print(f"{'='*60}\n")
        
        for i, user in enumerate(chain):
            indent = "    " * i
            arrow = "↓" if i < len(chain) - 1 else "★"
            level_label = user.get("_level", "unknown").upper()
            print(f"{indent}{arrow} [{level_label}] {user['displayName']}")
            print(f"{indent}  {user['jobTitle']}")
            print(f"{indent}  📧 {user['userPrincipalName']}")
            if i < len(chain) - 1:
                print()
        
        print(f"\n{'='*60}\n")


def calculate_distribution(num_users, pct_directors, pct_seniors, pct_mid):
    """Calculate the distribution of users based on percentages."""
    num_executives = 1
    remaining = num_users - num_executives
    
    total_pct = pct_directors + pct_seniors + pct_mid
    num_directors = max(1, int(remaining * pct_directors / total_pct)) if remaining > 0 else 0
    num_seniors = max(1, int(remaining * pct_seniors / total_pct)) if remaining > 1 else 0
    num_mid = remaining - num_directors - num_seniors
    
    if num_mid < 0:
        num_mid = 0
        num_seniors = remaining - num_directors
        if num_seniors < 0:
            num_seniors = 0
            num_directors = remaining
    
    return num_executives, num_directors, num_seniors, num_mid


def main():
    """Main entry point."""
    print("\n" + "="*60)
    print("WhereAt CosmosDB Dummy Data Generator")
    print("="*60 + "\n")
    
    try:
        num_users = int(input("Enter the number of users to generate: "))
        if num_users <= 0:
            print("Please enter a positive number.")
            return
    except ValueError:
        print("Invalid input. Please enter a number.")
        return
    
    # Default distribution: 1 exec / 2% directors / 5% senior / 92% mid
    pct_directors = 2
    pct_seniors = 5
    pct_mid = 92
    
    # Show default distribution preview
    num_exec, num_dir, num_sen, num_mid = calculate_distribution(num_users, pct_directors, pct_seniors, pct_mid)
    print(f"\nDefault distribution (1/{pct_directors}/{pct_seniors}/{pct_mid}):")
    print(f"  - Executives: {num_exec}")
    print(f"  - Directors:  {num_dir}")
    print(f"  - Senior:     {num_sen}")
    print(f"  - Mid-level:  {num_mid}")
    
    customize = input("\nCustomize distribution? (y/N): ").strip().lower()
    if customize == 'y':
        print("\nEnter percentages (exec is always 1):")
        try:
            pct_directors = int(input(f"  Directors % [{pct_directors}]: ") or str(pct_directors))
            pct_seniors = int(input(f"  Senior % [{pct_seniors}]: ") or str(pct_seniors))
            pct_mid = int(input(f"  Mid-level % [{pct_mid}]: ") or str(pct_mid))
            
            # Show updated distribution
            num_exec, num_dir, num_sen, num_mid = calculate_distribution(num_users, pct_directors, pct_seniors, pct_mid)
            print(f"\nCustom distribution:")
            print(f"  - Executives: {num_exec}")
            print(f"  - Directors:  {num_dir}")
            print(f"  - Senior:     {num_sen}")
            print(f"  - Mid-level:  {num_mid}")
        except ValueError:
            print("Invalid input. Using defaults.")
            pct_directors, pct_seniors, pct_mid = 2, 5, 92
    
    # Email domain configuration
    default_domain = "contoso.com"
    print(f"\nEmail domain: @{default_domain}")
    custom_domain = input(f"Change domain? (press Enter to keep, or type new domain): ").strip()
    if custom_domain:
        # Remove @ if user included it
        email_domain = custom_domain.lstrip("@")
        print(f"  Using: @{email_domain}")
    else:
        email_domain = default_domain
    
    generator = DataGenerator(email_domain=email_domain)
    generator.generate_organization(num_users, pct_directors, pct_seniors, pct_mid)


if __name__ == "__main__":
    main()
