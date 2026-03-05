class TaskManager:
    def __init__(self, filename='tasks.json'):
        self.filename = filename
        self.tasks = {}
        self.load_tasks()

    def add_task(self, subject, description, status='pending', date=None):
        task_id = str(uuid.uuid4())
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        self.tasks[task_id] = {'subject': subject, 'description': description, 'status': status, 'date': date}
        self.save_tasks()
        return task_id

    def update_task(self, task_id, subject=None, description=None, status=None, date=None):
        if task_id in self.tasks:
            if subject is not None:
                self.tasks[task_id]['subject'] = subject
            if description is not None:
                self.tasks[task_id]['description'] = description
            if status is not None:
                self.tasks[task_id]['status'] = status
            if date is not None:
                self.tasks[task_id]['date'] = date
            self.save_tasks()
            return True
        return False

    def remove_task(self, task_id):
        if task_id in self.tasks:
            del self.tasks[task_id]
            self.save_tasks()
            return True
        return False

    def list_tasks(self, filter_status=None, filter_subject=None):
        for task_id, info in self.tasks.items():
            if filter_status and info['status'] != filter_status:
                continue
            if filter_subject and filter_subject not in info['subject']:
                continue
            print(f"ID: {task_id}, Subject: {info['subject']}, Description: {info['description']}, Status: {info['status']}, Date: {info['date']}")

    def save_tasks(self):
        with open(self.filename, 'w') as file:
            json.dump(self.tasks, file, indent=4)

    def load_tasks(self):
        try:
            with open(self.filename, 'r') as file:
                self.tasks = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            self.tasks = {}
    
    def get_tasks(self, filter_status=None, filter_subject=None):
        filtered_tasks = []
        for task_id, info in self.tasks.items():
            if filter_status and info['status'] != filter_status:
                continue
            if filter_subject and filter_subject not in info['subject']:
                continue
            filtered_tasks.append({
                'id': task_id,
                'subject': info['subject'],
                'description': info['description'],
                'status': info['status'],
                'date': info['date']
            })
        return filtered_tasks