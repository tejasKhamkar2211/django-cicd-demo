
pipeline {

    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out Django application'
                checkout scm
            }
        }

        stage('Docker Build') {
            steps {
                echo 'Building Django Docker image'

                sh '''
                    docker build \
                    -t django-task-manager:latest .
                '''
            }
        }

        stage('Django Unit Tests') {
            steps {
                echo 'Running Django unit and API tests'

                sh '''
                    docker run --rm \
                    django-task-manager:latest \
                    python manage.py test
                '''
            }
        }

        stage('Docker Image Scan') {
            steps {
                echo 'Scanning Docker image using Trivy'

                sh '''
                    trivy image \
                    --exit-code 1 \
                    --severity CRITICAL \
                    django-task-manager:latest
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully!'
        }

        failure {
            echo 'Pipeline failed. Check Jenkins console output.'
        }

        always {
            echo 'Pipeline execution completed.'
        }
    }
}
