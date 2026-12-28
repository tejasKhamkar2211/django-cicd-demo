pipeline {

agent any

options {
    timestamps()
    disableConcurrentBuilds()
    timeout(time: 30, unit: 'MINUTES')
}

environment {
    DOCKER_IMAGE = 'omkarkhamkar/django-cicd-demo'
    EC2_HOST = 'ubuntu@98.81.162.199'
    CONTAINER_NAME = 'django-task-manager'
}

stages {

    stage('Checkout') {
        steps {
            echo 'Checking out Django application from main branch'
            checkout scm

            script {
                env.IMAGE_TAG = sh(
                    script: 'git rev-parse --short=12 HEAD',
                    returnStdout: true
                ).trim()
            }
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

                    docker tag django-task-manager:latest \
                    $DOCKER_IMAGE:$IMAGE_TAG

                    docker tag django-task-manager:latest \
                    $DOCKER_IMAGE:latest

                    docker push $DOCKER_IMAGE:$IMAGE_TAG

                    docker push $DOCKER_IMAGE:latest

                    docker logout
                '''
            }
        }
    }

    stage('Deploy Django Application to EC2') {

        steps {
            echo 'Deploying Django application to EC2'

            sshagent(credentials: ['django-ec2-ssh']) {

                sh '''
                    ssh -o StrictHostKeyChecking=accept-new \
                    $EC2_HOST \
                    "IMAGE='$DOCKER_IMAGE:$IMAGE_TAG' CONTAINER='$CONTAINER_NAME' bash -s" <<'REMOTE'

                    set -Eeuo pipefail

                    echo "Getting previous deployed image"

                    PREVIOUS_IMAGE=""

                    if docker inspect "$CONTAINER" >/dev/null 2>&1; then
                        PREVIOUS_IMAGE=$(docker inspect \
                            --format '{{.Config.Image}}' "$CONTAINER")
                    fi

                    echo "Previous image: $PREVIOUS_IMAGE"

                    echo "Pulling new image"

                    docker pull "$IMAGE"

                    echo "Stopping previous container"

                    docker rm -f "$CONTAINER" || true

                    echo "Starting new application"

                    docker run -d \
                        --name "$CONTAINER" \
                        --restart unless-stopped \
                        -p 8000:8000 \
                        "$IMAGE"

                    echo "Checking application health"

                    HEALTHY=false

                    for i in $(seq 1 30); do

                        if docker exec "$CONTAINER" python -c \
                            "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/', timeout=3)" \
                            >/dev/null 2>&1; then

                            HEALTHY=true
                            break
                        fi

                        echo "Waiting for Django application... attempt $i"

                        sleep 2
                    done

                    if [ "$HEALTHY" = "true" ]; then

                        echo "New deployment successful!"

                    else

                        echo "New deployment failed!"

                        docker logs "$CONTAINER" || true

                        docker rm -f "$CONTAINER" || true

                        if [ -n "$PREVIOUS_IMAGE" ]; then

                            echo "Starting rollback to previous version"

                            docker run -d \
                                --name "$CONTAINER" \
                                --restart unless-stopped \
                                -p 8000:8000 \
                                "$PREVIOUS_IMAGE"

                            echo "Verifying rollback"

                            ROLLBACK_OK=false

                            for i in $(seq 1 30); do

                                if docker exec "$CONTAINER" python -c \
                                    "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/', timeout=3)" \
                                    >/dev/null 2>&1; then

                                    ROLLBACK_OK=true
                                    break
                                fi

                                sleep 2
                            done

                            if [ "$ROLLBACK_OK" = "true" ]; then

                                echo "Rollback successful!"

                            else

                                echo "CRITICAL: Rollback failed!"

                                docker logs "$CONTAINER" || true

                            fi

                        else

                            echo "No previous version available for rollback"

                        fi

                        exit 1

                    fi

                    echo "Final container status"

                    docker ps --filter "name=$CONTAINER"

                    REMOTE
                '''
            }
        }
    }
}

post {
    success {
        echo 'Main branch CI/CD pipeline completed successfully!'
    }

    failure {
        echo 'Main branch CI/CD pipeline failed. Check Jenkins console output.'
    }

    always {
        echo 'Main branch pipeline execution completed.'
    }
}


}