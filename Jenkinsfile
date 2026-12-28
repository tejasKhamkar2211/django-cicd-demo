
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        VENV = '.venv'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out feature/task-api branch'
                checkout scm
            }
        }

        stage('Verify Branch') {
            steps {
                script {
                    if (env.BRANCH_NAME &&
                        env.BRANCH_NAME != 'feature/task-api') {
                        error("This pipeline is only for feature/task-api")
                    }
                }

                sh 'git branch --show-current'
            }
        }

        stage('Setup Python') {
            steps {
                sh '''
                    python3 --version
                    python3 -m venv ${VENV}
                    ${VENV}/bin/pip install --upgrade pip
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    ${VENV}/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Django System Check') {
            steps {
                sh '''
                    ${VENV}/bin/python manage.py check
                '''
            }
        }

        stage('Run Django Tests') {
            steps {
                sh '''
                    ${VENV}/bin/python manage.py test tests --verbosity=2
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Django CI pipeline completed!'
        }

        failure {
            echo 'FAILURE: Django CI pipeline failed. Check console output.'
        }

        always {
            echo 'Pipeline execution finished.'
        }
    }
}
