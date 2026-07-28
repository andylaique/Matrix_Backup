Description
This pull request introduces the core database models and schemas, establishing the application's foundational data layer. It maps out the necessary database tables, field types, and entity relationships to support upcoming feature development.

What is this? A backend update implementing the foundational database models and data validation schemas.
Why this? To create a robust, strongly typed data structures layer before building out API endpoints and business logic.
How are you doing this? By defining modular Object-Relational Mapping (ORM) classes and setting up request/response data validation structures.
Fixes
Type of change

New feature (non-breaking change which adds functionality)
Improvement
How Has This Been Tested?

Schema Generation: Generated and applied local database migrations to verify accurate table and constraint creation.
Model Validation: Programmatically instantiated the new models with mock data to test type-checking and constraint validation rules.
Checklist:

My code follows the style guidelines of this project
I have performed a self-review of my own code
I have commented my code, particularly in hard-to-understand areas
My changes generate no new warnings
-New and existing unit tests pass locally with my changes
