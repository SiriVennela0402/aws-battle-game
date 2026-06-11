from flask import Flask, render_template, jsonify, request
import json

application = Flask(__name__)



# AWS Services Database
aws_services = {
    "s3": {
        "name": "S3",
        "icon": "🪣",
        "type": "Storage",
        "description": "Scalable object storage",
        "color": "#FF9900",
        "uses": ["storage", "backup"],
        "connects_to": ["cloudfront", "lambda", "ec2"]
    },
    "ec2": {
        "name": "EC2",
        "icon": "💻",
        "type": "Compute",
        "description": "Virtual servers",
        "color": "#FF9900",
        "uses": ["compute", "web-server"],
        "connects_to": ["rds", "s3", "elb"]
    },
    "rds": {
        "name": "RDS",
        "icon": "🗄️",
        "type": "Database",
        "description": "Managed relational database",
        "color": "#527FFF",
        "uses": ["database", "sql"],
        "connects_to": ["ec2", "lambda"]
    },
    "lambda": {
        "name": "Lambda",
        "icon": "⚡",
        "type": "Compute",
        "description": "Serverless functions",
        "color": "#FF9900",
        "uses": ["serverless", "automation"],
        "connects_to": ["s3", "rds", "dynamodb", "sns"]
    },
    "dynamodb": {
        "name": "DynamoDB",
        "icon": "📊",
        "type": "Database",
        "description": "NoSQL database",
        "color": "#527FFF",
        "uses": ["nosql", "fast-reads"],
        "connects_to": ["lambda", "api-gateway"]
    },
    "cloudfront": {
        "name": "CloudFront",
        "icon": "🌐",
        "type": "Content Delivery",
        "description": "Global CDN",
        "color": "#FF9900",
        "uses": ["cdn", "fast-delivery"],
        "connects_to": ["s3"]
    },
    "elb": {
        "name": "ELB",
        "icon": "⚖️",
        "type": "Networking",
        "description": "Load balancer",
        "color": "#FF9900",
        "uses": ["load-balancing", "distribution"],
        "connects_to": ["ec2"]
    },
    "api-gateway": {
        "name": "API Gateway",
        "icon": "🔌",
        "type": "API",
        "description": "RESTful API gateway",
        "color": "#527FFF",
        "uses": ["api", "rest"],
        "connects_to": ["lambda", "ec2"]
    },
    "sns": {
        "name": "SNS",
        "icon": "📢",
        "type": "Messaging",
        "description": "Simple notification service",
        "color": "#FF9900",
        "uses": ["notifications", "messaging"],
        "connects_to": ["lambda", "sqs"]
    },
    "sqs": {
        "name": "SQS",
        "icon": "📮",
        "type": "Messaging",
        "description": "Message queue",
        "color": "#FF9900",
        "uses": ["queue", "messaging"],
        "connects_to": ["lambda"]
    }
}

# Learning Scenarios
learning_scenarios = [
    {
        "id": 1,
        "title": "Build a Static Website",
        "description": "Store files and serve them globally with low latency",
        "required_services": ["s3", "cloudfront"],
        "explanation": "S3 stores your files, CloudFront delivers them fast worldwide"
    },
    {
        "id": 2,
        "title": "Web Application Backend",
        "description": "Build a scalable web app with database",
        "required_services": ["ec2", "rds", "elb"],
        "explanation": "EC2 runs your app, RDS manages data, ELB distributes traffic"
    },
    {
        "id": 3,
        "title": "Serverless API",
        "description": "Build APIs without managing servers",
        "required_services": ["api-gateway", "lambda", "dynamodb"],
        "explanation": "API Gateway routes requests, Lambda runs code, DynamoDB stores data"
    },
    {
        "id": 4,
        "title": "Real-time Notifications",
        "description": "Send notifications to users in real-time",
        "required_services": ["sns", "lambda", "sqs"],
        "explanation": "SNS sends messages, Lambda processes events, SQS queues messages"
    },
    {
        "id": 5,
        "title": "Mobile App Backend",
        "description": "Build scalable backend for mobile applications",
        "required_services": ["api-gateway", "lambda", "dynamodb", "s3"],
        "explanation": "API Gateway exposes endpoints, Lambda handles logic, DynamoDB stores data, S3 stores media"
    },
    {
        "id": 6,
        "title": "Microservices Architecture",
        "description": "Deploy independent services that communicate",
        "required_services": ["ec2", "api-gateway", "sns", "sqs"],
        "explanation": "EC2 hosts services, API Gateway routes traffic, SNS/SQS enable async communication"
    },
    {
        "id": 7,
        "title": "Real-time Data Processing",
        "description": "Process streaming data and generate insights",
        "required_services": ["lambda", "sqs", "dynamodb", "cloudfront"],
        "explanation": "SQS collects events, Lambda processes them, DynamoDB stores results, CloudFront caches"
    },
    {
        "id": 8,
        "title": "Content Management System",
        "description": "Build a CMS with user uploads and global delivery",
        "required_services": ["ec2", "rds", "s3", "cloudfront"],
        "explanation": "EC2 runs CMS, RDS stores metadata, S3 stores media, CloudFront delivers globally"
    },
    {
        "id": 9,
        "title": "IoT Data Collection",
        "description": "Collect and process data from IoT devices",
        "required_services": ["api-gateway", "lambda", "dynamodb", "sns"],
        "explanation": "API Gateway receives device data, Lambda processes, DynamoDB stores, SNS alerts"
    },
    {
        "id": 10,
        "title": "E-commerce Platform",
        "description": "Build a complete e-commerce solution",
        "required_services": ["ec2", "rds", "s3", "elb", "cloudfront"],
        "explanation": "EC2 runs store, RDS stores products, S3 stores images, ELB balances, CloudFront serves"
    },
    {
        "id": 11,
        "title": "Analytics Dashboard",
        "description": "Build real-time analytics for business data",
        "required_services": ["api-gateway", "lambda", "dynamodb", "s3"],
        "explanation": "API Gateway ingests data, Lambda processes, DynamoDB stores metrics, S3 archives"
    },
    {
        "id": 12,
        "title": "Chat Application",
        "description": "Build a real-time chat application",
        "required_services": ["api-gateway", "lambda", "dynamodb", "sns"],
        "explanation": "API Gateway handles connections, Lambda processes messages, DynamoDB stores conversations"
    },
    {
        "id": 13,
        "title": "Video Streaming Service",
        "description": "Stream videos to users worldwide",
        "required_services": ["s3", "cloudfront", "lambda", "rds"],
        "explanation": "S3 stores videos, CloudFront delivers, Lambda generates thumbnails, RDS tracks viewing"
    },
    {
        "id": 14,
        "title": "Scheduled Batch Processing",
        "description": "Process large datasets on a schedule",
        "required_services": ["lambda", "s3", "dynamodb", "sns"],
        "explanation": "Lambda runs on schedule, reads S3, processes data, stores in DynamoDB, notifies via SNS"
    },
    {
        "id": 15,
        "title": "File Sharing Application",
        "description": "Build a secure file sharing platform",
        "required_services": ["s3", "lambda", "api-gateway", "dynamodb"],
        "explanation": "S3 stores files, Lambda handles uploads/downloads, API Gateway provides endpoints, DynamoDB tracks metadata"
    },
    {
        "id": 16,
        "title": "Batch Image Processing",
        "description": "Automatically process images at scale",
        "required_services": ["s3", "lambda", "sns"],
        "explanation": "S3 triggers Lambda on upload, Lambda processes images, SNS notifies when done"
    },
    {
        "id": 17,
        "title": "Real-time Collaboration Tool",
        "description": "Build a tool for real-time team collaboration",
        "required_services": ["lambda", "dynamodb", "api-gateway", "sns"],
        "explanation": "API Gateway handles WebSocket, Lambda manages state, DynamoDB stores documents, SNS broadcasts updates"
    },
    {
        "id": 18,
        "title": "Time-Series Database",
        "description": "Store and query time-series metrics efficiently",
        "required_services": ["dynamodb", "lambda", "cloudfront"],
        "explanation": "DynamoDB stores metrics with timestamps, Lambda queries, CloudFront caches results"
    },
    {
        "id": 19,
        "title": "Multi-tenant Application",
        "description": "Build an app serving multiple customers",
        "required_services": ["rds", "s3", "api-gateway", "lambda"],
        "explanation": "RDS stores tenant data, S3 stores files, API Gateway routes requests, Lambda isolates tenants"
    },
    {
        "id": 20,
        "title": "Log Aggregation & Analysis",
        "description": "Centralize and analyze logs from multiple sources",
        "required_services": ["s3", "lambda", "dynamodb"],
        "explanation": "S3 stores raw logs, Lambda parses them, DynamoDB indexes for quick search"
    },
    {
        "id": 21,
        "title": "Database Migration Pipeline",
        "description": "Migrate data from on-prem to AWS",
        "required_services": ["lambda", "rds", "s3"],
        "explanation": "Lambda orchestrates migration, RDS is target, S3 stores backups during process"
    },
    {
        "id": 22,
        "title": "Multi-Region Failover",
        "description": "Build resilient apps across multiple regions",
        "required_services": ["ec2", "rds", "elb"],
        "explanation": "EC2 in multiple regions, RDS read replicas, ELB routes to healthy regions"
    },
    {
        "id": 23,
        "title": "Disaster Recovery System",
        "description": "Implement backup and recovery procedures",
        "required_services": ["s3", "rds", "ec2"],
        "explanation": "S3 backs up data, RDS has automated backups, EC2 can be recreated from AMI"
    },
    {
        "id": 24,
        "title": "Real-time Alerting System",
        "description": "Monitor metrics and alert on thresholds",
        "required_services": ["dynamodb", "sns", "lambda"],
        "explanation": "DynamoDB stores metrics, Lambda checks thresholds, SNS sends alerts to admins"
    },
    {
        "id": 25,
        "title": "Machine Learning Inference",
        "description": "Deploy ML models for real-time predictions",
        "required_services": ["lambda", "s3", "api-gateway"],
        "explanation": "Lambda runs inference code, S3 stores model artifacts, API Gateway exposes predictions"
    },
    {
        "id": 26,
        "title": "Data Lake Architecture",
        "description": "Build a centralized data repository",
        "required_services": ["s3", "lambda", "dynamodb"],
        "explanation": "S3 is data lake storage, Lambda ETL processes data, DynamoDB indexes for query"
    },
    {
        "id": 27,
        "title": "GraphQL API Backend",
        "description": "Build flexible APIs with GraphQL",
        "required_services": ["api-gateway", "lambda", "dynamodb"],
        "explanation": "API Gateway routes GraphQL, Lambda resolves queries, DynamoDB stores data"
    },
    {
        "id": 28,
        "title": "Event-Driven Architecture",
        "description": "Build systems that react to events",
        "required_services": ["s3", "sns", "lambda", "sqs"],
        "explanation": "S3/SNS emit events, Lambda reacts, SQS decouples components"
    },
    {
        "id": 29,
        "title": "Security-First Application",
        "description": "Build an app with security best practices",
        "required_services": ["api-gateway", "lambda", "rds"],
        "explanation": "API Gateway validates requests, Lambda enforces permissions, RDS encrypts data"
    },
    {
        "id": 30,
        "title": "Virtual Private Cloud Network",
        "description": "Design secure isolated networks in AWS",
        "required_services": ["ec2", "rds", "elb"],
        "explanation": "EC2 in VPC subnets, RDS in private subnet, ELB in public subnet for security"
    },
    {
        "id": 31,
        "title": "Application Monitoring & Logging",
        "description": "Monitor app performance and troubleshoot issues",
        "required_services": ["dynamodb", "lambda", "s3"],
        "explanation": "Lambda logs to CloudWatch, DynamoDB metrics tracked, S3 stores long-term logs"
    },
    {
        "id": 32,
        "title": "Identity & Access Management",
        "description": "Control who can access AWS resources",
        "required_services": ["ec2", "s3", "rds"],
        "explanation": "IAM policies control access to EC2, S3 buckets, RDS databases"
    },
    {
        "id": 33,
        "title": "Auto-Scaling Web Application",
        "description": "Automatically scale app based on demand",
        "required_services": ["ec2", "elb", "rds"],
        "explanation": "Auto Scaling adjusts EC2 instances, ELB distributes load, RDS handles increased connections"
    },
    {
        "id": 34,
        "title": "High-Performance Caching Layer",
        "description": "Cache frequently accessed data for speed",
        "required_services": ["dynamodb", "lambda", "s3"],
        "explanation": "DynamoDB as cache layer, Lambda invalidates cache, S3 stores original data"
    }
]


@application.route('/')
def home():
    return render_template('index.html')

@application.route('/builder')
def builder():
    return render_template('builder.html')

@application.route('/api/services')
def get_services():
    return jsonify(aws_services)

@application.route('/api/scenarios')
def get_scenarios():
    return jsonify(learning_scenarios)

@application.route('/api/scenario/<int:scenario_id>')
def get_scenario_details(scenario_id):
    scenario = next((s for s in learning_scenarios if s['id'] == scenario_id), None)
    if not scenario:
        return jsonify({'error': 'Scenario not found'}), 404
    
    # Get all services needed for this scenario
    required_services = {}
    for service_key in scenario['required_services']:
        if service_key in aws_services:
            required_services[service_key] = aws_services[service_key]
    
    return jsonify({
        'scenario': scenario,
        'services': required_services
    })

@application.route('/api/validate-architecture', methods=['POST'])
def validate_architecture():
    data = request.json
    selected_services = data.get('services', [])
    scenario_id = data.get('scenario_id')
    
    scenario = next((s for s in learning_scenarios if s['id'] == scenario_id), None)
    if not scenario:
        return jsonify({'valid': False, 'message': 'Scenario not found'})
    
    required = set(scenario['required_services'])
    selected = set(selected_services)
    
    if required.issubset(selected):
        return jsonify({
            'valid': True,
            'message': 'Perfect! You built the correct architecture!',
            'explanation': scenario['explanation']
        })
    else:
        missing = required - selected
        return jsonify({
            'valid': False,
            'message': 'Not quite right. Try again! Think about what services might be needed.',
            'missing': list(missing)
        })

@application.route('/profile')
def profile():
    return render_template('profile.html')

@application.route('/api/user-stats')
def get_user_stats():
    # In a real app, this would come from a database
    # For now, we'll send mock data that the frontend will manage
    return jsonify({
        'username': 'User',
        'labs_completed': 0,
        'accuracy': 0,
        'total_attempts': 0,
        'rank': 'Beginner'
    })

@application.route('/api/leaderboard')
def get_leaderboard():
    # Mock leaderboard data
    leaderboard = [
        {'rank': 1, 'username': 'Cloud Master', 'labs_completed': 14, 'accuracy': 100},
        {'rank': 2, 'username': 'AWS Pro', 'labs_completed': 12, 'accuracy': 95},
        {'rank': 3, 'username': 'Architecture Guru', 'labs_completed': 11, 'accuracy': 91},
        {'rank': 4, 'username': 'Lambda Legend', 'labs_completed': 10, 'accuracy': 88},
        {'rank': 5, 'username': 'DevOps Ninja', 'labs_completed': 9, 'accuracy': 85},
    ]
    return jsonify(leaderboard)

if __name__ == '__main__':
    application.run(debug=True)