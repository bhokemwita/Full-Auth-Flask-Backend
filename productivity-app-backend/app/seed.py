#!/usr/bin/env python3
"""
Seed database with sample data
"""
from app import create_app, db
from app.models import User, Note
from datetime import datetime, timedelta
import random

def seed_database():
    """Seed the database with sample data"""
    app = create_app()
    
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        print("🌱 Seeding database...")
        print("=" * 50)
        
        # Create users
        print("\n📋 Creating users...")
        
        users_data = [
            {'username': 'alice', 'email': 'alice@example.com', 'password': 'Password123'},
            {'username': 'bob', 'email': 'bob@example.com', 'password': 'Password123'},
            {'username': 'charlie', 'email': 'charlie@example.com', 'password': 'Password123'},
        ]
        
        users = []
        for u_data in users_data:
            user = User(username=u_data['username'], email=u_data['email'])
            user.set_password(u_data['password'])
            db.session.add(user)
            users.append(user)
        
        db.session.commit()
        print(f"   ✓ Created {len(users)} users")
        
        # Create notes for each user
        print("\n📋 Creating notes...")
        
        categories = ["General", "Work", "Personal", "Ideas", "Tasks", "Other"]
        note_templates = [
            ("Meeting Notes", "Discussed project timeline and deliverables."),
            ("Grocery List", "Milk, eggs, bread, vegetables, fruits."),
            ("Idea", "New app feature: dark mode with custom themes."),
            ("Workout Plan", "Monday: Chest, Tuesday: Back, Wednesday: Legs."),
            ("Reading List", "Atomic Habits, Deep Work, Clean Code."),
            ("Daily Journal", "Today was productive. Finished the project."),
            ("Recipe", "Pasta with garlic, olive oil, and fresh herbs."),
            ("Project Ideas", "Build a habit tracker app with gamification."),
            ("Learning Goals", "Learn Python, Flask, and React this month."),
            ("Budget", "Monthly expenses: Rent $1500, Food $500, Utilities $200."),
        ]
        
        total_notes = 0
        for user in users:
            # Create 5-10 notes per user
            num_notes = random.randint(5, 10)
            for i in range(num_notes):
                template_idx = random.randint(0, len(note_templates) - 1)
                title, content_template = note_templates[template_idx]
                
                # Add some variation
                title = f"{title} {i+1}" if i > 0 else title
                content = f"{content_template} (Note {i+1})" if i > 0 else content_template
                
                note = Note(
                    title=title,
                    content=content,
                    category=random.choice(categories),
                    is_archived=random.choice([True, False]) if i % 3 == 0 else False,
                    user_id=user.id,
                    created_at=datetime.now() - timedelta(days=random.randint(0, 30)),
                )
                db.session.add(note)
                total_notes += 1
        
        db.session.commit()
        print(f"   ✓ Created {total_notes} notes")
        
        print("\n" + "=" * 50)
        print("✅ Database seeding complete!")
        print(f"\n📊 Summary:")
        print(f"   - {len(users)} users")
        print(f"   - {total_notes} notes")

if __name__ == '__main__':
    seed_database()