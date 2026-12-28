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

    stage('Docker Image Push to Docker Hub') {

        when {
            branch 'main'
        }

        steps {
            echo 'Authenticating with Docker Hub'

            withCredentials([
                usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USERNAME',
                    passwordVariable: 'DOCKER_PASSWORD'
                )
            ]) {

                sh '''
                    echo "$DOCKER_PASSWORD" | docker login \
                    -u "$DOCKER_USERNAME" \
                    --password-stdin
                '''

                echo 'Tagging Docker image'

                sh '''
                    docker tag django-task-manager:latest \
                    omkarkhamkar/django-cicd-demo:latest
                '''

                echo 'Pushing Docker image to Docker Hub'

                sh '''
                    docker push \
                    omkarkhamkar/django-cicd-demo:latest
                '''

                sh 'docker logout'
            }
        }
    }

    stage('Deploy Django Application to EC2') {

        when {
            branch 'main'
        }

        steps {
            echo 'Deploying Django application to EC2'

            sshagent(credentials: ['django-ec2-ssh']) {

                sh '''
                    ssh -o StrictHostKeyChecking=accept-new \
                    ubuntu@98.81.162.199 '

                        docker pull omkarkhamkar/django-cicd-demo:latest

                        docker rm -f django-task-manager || true

                        docker run -d \
                        --name django-task-manager \
                        --restart unless-stopped \
                        -p 8000:8000 \
                        omkarkhamkar/django-cicd-demo:latest

                    '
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
        echo 'Pipeline failed. Check Jenkins console output.'
    }

    always {
        echo 'Pipeline execution completed.'
    }
}


}