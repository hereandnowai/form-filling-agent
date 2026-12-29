# Data Model: LangGraph Job Application Agent

## Entities

### UserProfile
Information about the applicant.
- `first_name`: string
- `last_name`: string
- `email`: string
- `phone`: string
- `linkedin_url`: string
- `github_url`: string
- `skills`: list[string]
- `experience`: list[ExperienceItem]
- `education`: list[EducationItem]

### ExperienceItem
- `company`: string
- `role`: string
- `start_date`: string
- `end_date`: string (or "Present")
- `description`: string

### FormField
Representation of an HTML input field.
- `id`: string
- `name`: string
- `type`: string (text, email, file, select, radio)
- `label`: string
- `is_required`: boolean
- `value`: string (assigned by agent)

### ApplicationState (LangGraph State)
- `url`: string
- `user_profile`: UserProfile
- `current_step`: string
- `detected_fields`: list[FormField]
- `filled_fields`: list[FormField]
- `submission_status`: string (pending, error, success)
- `error_message`: string (optional)
