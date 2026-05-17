# Phishing URL Detection

A Django-based web application that uses machine learning models to detect and classify phishing URLs in real-time.

## Features

- **URL Analysis**: Real-time detection of phishing URLs
- **Machine Learning Models**: Dual ML model approach for text and URL-based features
- **User Authentication**: Secure user registration, login, and password management
- **Database Management**: SQLite database for storing analysis results and user data
- **Responsive UI**: Bootstrap-based responsive web interface
- **Reporting**: Generate detailed reports of analyzed URLs
- **Profile Management**: User profile management with profile images

## Tech Stack

- **Backend**: Django 3.x
- **Frontend**: HTML5, CSS3, JavaScript
- **Database**: SQLite3
- **ML Models**: Transformer-based models (saved in `.safetensors` format)
- **Server**: Django's built-in development server / WSGI-compatible servers

## Project Structure

```
Project/
├── App/                          # Main Django application
│   ├── migrations/              # Database migrations
│   ├── templates/               # HTML templates
│   │   ├── app/                # Application templates
│   │   └── users/              # User authentication templates
│   ├── static/                 # CSS, JS, fonts, images
│   │   ├── css/               # Stylesheets
│   │   ├── js/                # JavaScript files
│   │   ├── images/            # Images
│   │   └── webfonts/          # Font files
│   ├── saved_text_model/       # Text classification model
│   ├── saved_url_model/        # URL feature model
│   ├── admin.py               # Django admin configuration
│   ├── forms.py               # Django forms
│   ├── models.py              # Database models
│   ├── urls.py                # URL routing
│   └── views.py               # View handlers
├── Project/                    # Django project settings
│   ├── settings.py            # Django settings
│   ├── urls.py                # Main URL configuration
│   ├── wsgi.py                # WSGI entry point
│   └── asgi.py                # ASGI entry point
├── media/                     # User-uploaded media
├── profile_images/            # User profile images
├── manage.py                  # Django management script
└── db.sqlite3                 # SQLite database
```

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Git

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/summaproject/Phishing-URL-Detection.git
   cd Phishing-URL-Detection
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   If `requirements.txt` doesn't exist, install key packages:
   ```bash
   pip install django
   ```

4. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (admin account)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   
   The application will be available at `http://127.0.0.1:8000/`

## Usage

### User Registration & Login
1. Navigate to the registration page
2. Create a new account with email and password
3. Login with your credentials

### Analyzing URLs
1. Navigate to the main application page
2. Enter a URL to analyze
3. View real-time detection results
4. Results are saved to your profile

### Viewing Reports
- Access reports from the Reports section
- View historical analysis results
- Export data if available

### Admin Dashboard
- Access at `/admin` with superuser credentials
- Manage users, URLs, and analysis results

## Machine Learning Models

The application uses two pre-trained models:

- **Text Model** (`App/saved_text_model/`): Analyzes textual features of URLs
- **URL Model** (`App/saved_url_model/`): Analyzes URL structure and characteristics

**Note**: Large model files (.safetensors) are excluded from this repository due to GitHub file size limits. 

To use the models, ensure they are placed in their respective directories:
- `App/saved_text_model/model.safetensors`
- `App/saved_url_model/model.safetensors`

Contact the project maintainer for model files.

## Configuration

### Database
- Default: SQLite3 (`db.sqlite3`)
- To use PostgreSQL/MySQL, update `DATABASES` in `Project/settings.py`

### Static Files
```bash
python manage.py collectstatic
```

### Environment Variables
Create a `.env` file in the root directory for sensitive data:
```
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Troubleshooting

### Port Already in Use
```bash
python manage.py runserver 8080
```

### Database Issues
```bash
python manage.py migrate --run-syncdb
```

### Static Files Not Loading
```bash
python manage.py collectstatic --no-input
```

## API Endpoints

- `GET /` - Home page
- `POST /analyze/` - Analyze a URL
- `GET /report/` - View analysis reports
- `/admin/` - Django admin panel
- `/users/` - User authentication routes

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Contact

For questions or support, please reach out to the project maintainer at your-email@example.com

## Acknowledgments

- Django community
- Hugging Face for transformer models
- Bootstrap for UI framework
- FontAwesome for icons
