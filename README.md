📝 Description
This pull request introduces the core database schemas and models to establish the project's data layer. It defines the structured object mappings, relationship constraints, and data validation rules required to support upcoming API feature implementations.
❓ Context Questions

- What is this? A backend architecture update that implements the foundational database models and data schemas.
- Why this? To establish a robust, strongly-typed data layer and formalize tables, fields, and relationships before building business logic.
- How are you doing this? By creating modular model classes, configuring entity relationships, and setting up base schemas for request/response validation.

🔗 Relations & Dependencies

- Dependencies: requirements.txt (including ORM/validation packages like SQLAlchemy, Pydantic, or Prisma)
- Fixes / Jira Task: [Insert Jira Link Here]

🛠️ Type of Change

- New feature (Non-breaking change which adds functionality)
- Improvement (Enhances data structure definition)

🧪 How Has This Been Tested?
The schema configurations and object models have been validated locally within an isolated runtime environment:

- Migration Verification: Generated and tested local database migration scripts to confirm successful schema generation.
- Validation Testing: Instantiated sample models locally within the matrix-env environment to ensure data constraints and types work as intended.

☑️ Checklist

- My code follows the style guidelines of this project
- I have performed a self-review of my own code
- My changes generate no new warnings
