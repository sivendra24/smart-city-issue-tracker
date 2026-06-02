# Smart City Issue Tracker

A Smart City Issue Tracker is a web-based application developed to help citizens report and monitor civic issues within their city. The system provides a centralized platform where users can raise complaints related to public infrastructure and services, while administrators and workers can efficiently manage and resolve them. The application follows a role-based approach to ensure smooth communication between citizens, city authorities, and maintenance staff.

## Objectives

* Provide a simple platform for reporting city issues.
* Enable administrators to manage and assign reported issues.
* Allow workers to update the progress of assigned tasks.
* Improve transparency in issue resolution.
* Maintain records of complaints, feedback, and notifications.

## Technology Stack

### Backend

* Python
* Flask
* Flask-JWT-Extended
* Flask-SQLAlchemy
* Flask-CORS

### Frontend

* HTML
* CSS
* JavaScript
* Boots Trap

### Database

* SQLite (Development)
* PostgreSQL

## Features

* User Registration and Login
* JWT-Based Authentication
* Role-Based Access Control
* Issue Reporting and Tracking
* Issue Assignment to Workers
* Status Management
* Feedback Submission
* Notifications System
* Analytics Dashboard
* Secure API Endpoints

## User Roles

### Citizen

* Register and login to the system.
* Report city-related issues.
* View submitted complaints.
* Track issue status.
* Provide feedback after issue resolution.

### Admin

* View all reported issues.
* Assign issues to workers.
* Monitor complaint progress.
* Access analytics and reports.
* Manage system operations.

### Worker

* View assigned issues.
* Update issue status.
* Mark issues as resolved.
* Assist in complaint management.

## Project Structure

```text
smart-city-issue-tracker/
│
├── backend/
│   │
│   ├── app/
│   │   ├── middleware/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── utils/
│   │   ├── __init__.py
│   │   └── extensions.py
│   │
│   ├── config.py
│   └── run.py
│
├── frontend/
│   ├── static/
│   └── templates/
│
├── database/
│
├── requirements.txt
│
└── README.md
```

## Installation and Setup

### Step 1: Create Virtual Environment

```powershell
python -m venv venv
```

### Step 2: Activate Virtual Environment

```powershell
venv\Scripts\activate
```

### Step 3: Install Dependencies

```powershell
venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 4: Run the Application

```powershell
venv\Scripts\python.exe backend\run.py
```

## Access the Application

Open the following URL in your browser:

```text
http://127.0.0.1:5000/login
```

## Available Pages

```text
/login
/register
/citizen/dashboard
/admin/dashboard
/worker/dashboard
```

## API Endpoints

### Authentication

```text
POST /api/register
POST /api/login
GET  /api/profile
```

### Issue Management

```text
POST  /api/issues
GET   /api/issues
GET   /api/issues/<id>
PATCH /api/issues/<id>/assign
PATCH /api/issues/<id>/status
```

### Feedback and Notifications

```text
POST /api/feedback/<id>
GET  /api/notifications
GET  /api/analytics
```

## Authentication

Protected API routes require a valid JWT token.

```text
Authorization: Bearer <token>
```

## Workflow

1. A citizen registers and logs into the system.
2. The citizen reports a city-related issue.
3. The administrator reviews the complaint.
4. The administrator assigns the issue to a worker.
5. The worker updates the status during resolution.
6. The citizen tracks progress and provides feedback.
7. Analytics and notifications help monitor overall system performance.

## Future Enhancements

* Image upload support for complaints.
* GPS-based issue location tracking.
* Email and SMS notifications.
* Real-time updates using WebSockets.
* Mobile application support.
* AI-based issue categorization and prioritization.

## Conclusion

The Smart City Issue Tracker provides an efficient solution for managing civic complaints and improving communication between citizens and municipal authorities. Through role-based access control, secure authentication, issue tracking, and analytics, the system promotes transparency, accountability, and faster resolution of city-related problems.
