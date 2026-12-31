pipeline {
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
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
                    test -f app.py
                    test -f requirements.txt
                    test -f Dockerfile
                    test -f docker-compose.yml
                    test -f Jenkinsfile
                    echo "Project files verified successfully."
                '''
            }
        }

        stage('Verify Docker Environment') {
            steps {
                sh '''
                    set -eu
                    docker --version
                    docker compose version
                    docker version
                '''
            }
        }

        stage('Build Flask Docker Image') {
            steps {
                sh '''
                    set -eu

                    IMAGE_TAG="flask-app:jenkins-${BUILD_NUMBER}"

                    docker build -t "$IMAGE_TAG" .

                    docker image inspect "$IMAGE_TAG" > /dev/null

                    echo "Docker image built successfully: $IMAGE_TAG"
                '''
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
