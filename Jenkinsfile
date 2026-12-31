
pipeline {
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    environment {
        DOCKER_HOST = 'tcp://docker:2376'
        DOCKER_TLS_VERIFY = '1'
        DOCKER_CERT_PATH = '/certs/client'

        COMPOSE_PROJECT_NAME = 'flask-ci'
        FLASK_HOST_PORT = '3001'
        MYSQL_HOST_PORT = '3307'
    }

    stages {

        stage('Checkout Source Code') {
            steps {
                checkout scm
                echo 'GitHub source code downloaded successfully!'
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
                    test -f db/init/01-create-students.sql

                    echo "All project files verified."
                '''
            }
        }

        stage('Verify Docker Environment') {
            steps {
                sh '''
                    set -eu
                    docker --version
                    docker compose version
                    docker info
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

                    echo "Built image: $IMAGE_TAG"
                '''
            }
        }

        stage('Deploy Using Docker Compose') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'mysql-root-password-ci',
                        variable: 'DB_PASSWORD'
                    )
                ]) {
                    sh '''
                        set -eu

                        export FLASK_IMAGE_TAG="flask-app:jenkins-${BUILD_NUMBER}"

                        docker compose -p "$COMPOSE_PROJECT_NAME" config --quiet

                        docker compose -p "$COMPOSE_PROJECT_NAME" up -d --no-build

                        docker compose -p "$COMPOSE_PROJECT_NAME" ps

                        echo "Deployment completed."
                    '''
                }
            }
        }

        stage('API Smoke Test') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'mysql-root-password-ci',
                        variable: 'DB_PASSWORD'
                    )
                ]) {
                    sh '''
                        set -eu

                        export FLASK_IMAGE_TAG="flask-app:jenkins-${BUILD_NUMBER}"

                        attempt=1

                        while [ "$attempt" -le 30 ]; do

                            if docker compose -p "$COMPOSE_PROJECT_NAME" exec -T flask python -c "import json,urllib.request; r=urllib.request.urlopen('http://127.0.0.1:3000/api/students', timeout=5); data=json.loads(r.read().decode()); assert isinstance(data,list); print('HTTP status:',r.status,'Student records:',len(data))"
                            then
                                echo "API smoke test successful!"
                                exit 0
                            fi

                            echo "Waiting for Flask API... Attempt $attempt"
                            sleep 2
                            attempt=$((attempt+1))

                        done

                        docker compose -p "$COMPOSE_PROJECT_NAME" logs --no-color

                        echo "API smoke test failed."
                        exit 1
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'CI/CD Pipeline completed successfully!'
        }

        failure {
            echo 'CI/CD Pipeline failed. Check the console output.'
        }
    }
}
