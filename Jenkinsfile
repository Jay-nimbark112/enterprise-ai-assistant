
pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
    }

    environment {
        PROJECT_NAME = 'enterprise-ai-assistant'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Downloading source code from GitHub...'
                checkout scm
            }
        }

        stage('Build Backend') {
            steps {
                echo 'Building backend Docker image...'

                sh '''
                    docker build \
                        -t enterprise-ai-backend:latest \
                        ./backend
                '''
            }
        }

        stage('Build Frontend') {
            steps {
                echo 'Building frontend Docker image...'

                sh '''
                    docker build \
                        -t enterprise-ai-frontend:latest \
                        --build-arg NEXT_PUBLIC_API_URL=http://localhost:8000 \
                        ./frontend
                '''
            }
        }

        stage('Deploy') {
            steps {
                echo 'Deploying application...'

                withCredentials([
                    file(credentialsId: 'backend-env', variable: 'BACKEND_ENV')
                ]) {
                    sh '''
                        set -eu

                        cp "$BACKEND_ENV" backend/.env
                        trap 'rm -f backend/.env' EXIT

                        docker compose up -d --no-build backend frontend
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully!'
        }

        failure {
            echo 'Pipeline failed!'
        }
    }
}
