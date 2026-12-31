pipeline {
    agent any

    options {
        timestamps()
    }

    stages {

        stage('Checkout Source Code') {
            steps {
                checkout scm
                echo 'Source code retrieved successfully!'
            }
        }

        stage('Verify Project Files') {
            steps {
                sh '''
                    set -eu

                    echo "Checking Flask project files..."

                    test -f app.py
                    test -f requirements.txt
                    test -f Dockerfile
                    test -f docker-compose.yml
                    test -f .gitignore

                    echo "All required project files are available."
                '''
            }
        }

        stage('Build Information') {
            steps {
                echo 'Flask Student Management project verified.'
                echo 'Ready for Docker build integration.'
            }
        }
    }

    post {
        success {
            echo 'CI Pipeline completed successfully!'
        }

        failure {
            echo 'CI Pipeline failed. Check the console output.'
        }
    }
}
