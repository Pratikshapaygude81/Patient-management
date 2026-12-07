# SQL vs Django ORM – Complete Query Comparison Guide
# References:-https://medium.com/@bharathofficial05/django-models-explained-orm-vs-raw-sql-vs-sequelize-d37341aa5260
## 1. Introduction

Django ORM (Object Relational Mapper) allows developers to interact with databases using Python code instead of writing SQL queries manually.

Every Django ORM query is translated into an equivalent SQL query, which is executed against the database.

The purpose of this document is to understand the relationship between SQL queries and their equivalent Django ORM queries.

**Example models used throughout this document:**
- Patient
- Provider
- Specialization
- Appointment

---

# 2. Basic Query Comparisons

## 2.1 Retrieve All Records

**SQL**
```sql
SELECT * FROM patient;
```

**Django ORM**
```python
Patient.objects.all()
```

## 2.2 Retrieve a Single Record

**SQL**
```sql
SELECT * FROM patient
WHERE id = 1;
```

**Django ORM**
```python
Patient.objects.get(id=1)
```

## 2.3 Filtering Records

**SQL**
```sql
SELECT * FROM patient
WHERE age > 25;
```

**Django ORM**
```python
Patient.objects.filter(age__gt=25)
```

## 2.4 Multiple Conditions (AND)

**SQL**
```sql
SELECT * FROM patient
WHERE age > 25 AND name = 'Rahul';
```

**Django ORM**
```python
Patient.objects.filter(age__gt=25, name='Rahul')
```

## 2.5 Multiple Conditions (OR)

**SQL**
```sql
SELECT * FROM patient
WHERE age > 25 OR age < 18;
```

**Django ORM**
```python
from django.db.models import Q

Patient.objects.filter(
    Q(age__gt=25) | Q(age__lt=18)
)
```

## 2.6 Selecting Specific Columns

**SQL**
```sql
SELECT name, age, email
FROM patient;
```

**Django ORM**
```python
Patient.objects.values('name', 'age', 'email')
```

## 2.7 Ordering Records

**SQL**
```sql
SELECT * FROM patient
ORDER BY age ASC;
```

**Django ORM**
```python
Patient.objects.order_by('age')
```

Descending order:

```python
Patient.objects.order_by('-age')
```

## 2.8 Searching Records

**SQL**
```sql
SELECT * FROM patient
WHERE name LIKE '%rahul%';
```

**Django ORM**
```python
Patient.objects.filter(name__icontains='rahul')
```

## 2.9 Limiting Records

**SQL**
```sql
SELECT * FROM patient
LIMIT 5;
```

**Django ORM**
```python
Patient.objects.all()[:5]
```

## 2.10 Counting Records

**SQL**
```sql
SELECT COUNT(*) FROM patient;
```

**Django ORM**
```python
Patient.objects.count()
```

---

# 3. Create, Update and Delete Operations

## 3.1 Insert a Record

**SQL**
```sql
INSERT INTO patient (name, age, email)
VALUES ('Rahul', 25, 'rahul@example.com');
```

**Django ORM**
```python
Patient.objects.create(
    name='Rahul',
    age=25,
    email='rahul@example.com'
)
```

## 3.2 Update a Record

**SQL**
```sql
UPDATE patient
SET age = 26
WHERE id = 1;
```

**Django ORM**
```python
Patient.objects.filter(id=1).update(age=26)
```

## 3.3 Delete a Record

**SQL**
```sql
DELETE FROM patient
WHERE id = 1;
```

**Django ORM**
```python
Patient.objects.filter(id=1).delete()
```

---

# 4. Database Relationships and JOINs

JOINs are used to retrieve data from multiple related tables.

In Django, relationships are defined using model fields such as:
- ForeignKey
- OneToOneField
- ManyToManyField

Django ORM can automatically generate SQL JOINs when we access or filter related fields.

## 4.1 ForeignKey Relationship

**Concept:**

A ForeignKey represents a Many-to-One relationship.

For example:
- One patient can have multiple appointments.
- Each appointment belongs to one patient.

**Django Model**
```python
class Appointment(models.Model):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='appointments'
    )
```

The `Appointment` table contains a `patient_id` column that references the primary key of the `Patient` table.

**SQL equivalent**
```sql
SELECT *
FROM appointment
WHERE patient_id = 1;
```

**Django ORM**
```python
Appointment.objects.filter(patient_id=1)
```

### Accessing the related object

**SQL**
```sql
SELECT appointment.*, patient.*
FROM appointment
INNER JOIN patient
ON appointment.patient_id = patient.id;
```

**Django ORM**
```python
appointment = Appointment.objects.get(id=1)

appointment.patient.name
```

Django follows the ForeignKey relationship to access the associated patient.

## 4.2 One-to-One Relationship

**Concept:**

A OneToOneField establishes a relationship where one record in a table is associated with only one record in another table.

For example:
- One user has one patient profile.
- One patient profile belongs to one user.

**Django Model**
```python
class Patient(models.Model):
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE
    )
```

**SQL**
```sql
SELECT *
FROM patient
INNER JOIN custom_user
ON patient.user_id = custom_user.id;
```

**Django ORM**
```python
Patient.objects.select_related('user')
```

To access the related user:

```python
patient = Patient.objects.get(id=1)

patient.user.username
```

## 4.3 Many-to-Many Relationship

**Concept:**

A ManyToManyField establishes a relationship where multiple records in one table can be associated with multiple records in another table.

For example:
- One provider can have multiple specializations.
- One specialization can belong to multiple providers.

**Django Model**
```python
class Provider(models.Model):
    specializations = models.ManyToManyField(
        Specialization,
        related_name='providers'
    )
```

Django automatically creates an intermediate junction table to maintain this relationship.

### SQL table structure

There are three tables:

1. Provider
2. Specialization
3. Provider_Specialization (intermediate table)

**SQL JOIN**
```sql
SELECT provider.*, specialization.*
FROM provider
INNER JOIN provider_specialization
ON provider.id = provider_specialization.provider_id
INNER JOIN specialization
ON provider_specialization.specialization_id = specialization.id;
```

**Django ORM**
```python
Provider.objects.prefetch_related('specializations')
```

To access specializations:

```python
provider = Provider.objects.get(id=1)

provider.specializations.all()
```

**Important:** Django's `prefetch_related()` generally executes separate queries and combines the results in Python. It does not necessarily generate the same SQL JOIN shown above.

---

# 5. select_related() vs prefetch_related()

Both methods are used to reduce unnecessary database queries and solve the N+1 query problem.

However, they work differently.

## 5.1 select_related()

**Purpose:** Retrieves related objects using SQL JOINs in a single database query.

It is used for:
- ForeignKey
- OneToOneField

**Without select_related()**

```python
appointments = Appointment.objects.all()

for appointment in appointments:
    print(appointment.patient.name)
```

If there are 10 appointments belonging to different patients, accessing each patient's details can cause additional database queries.

This is called the N+1 query problem.

**With select_related()**

```python
appointments = Appointment.objects.select_related(
    'patient'
)

for appointment in appointments:
    print(appointment.patient.name)
```

**SQL concept**
```sql
SELECT appointment.*, patient.*
FROM appointment
INNER JOIN patient
ON appointment.patient_id = patient.id;
```

Instead of fetching related patients separately, Django retrieves them using a JOIN.

## 5.2 prefetch_related()

**Purpose:** Retrieves related objects using separate queries and connects the results in Python.

It is used for:
- ManyToManyField
- Reverse ForeignKey relationships
- Other multi-valued relationships

**Example:**

Get all providers with their specializations.

**Without prefetch_related()**
```python
providers = Provider.objects.all()

for provider in providers:
    print(provider.specializations.all())
```

Accessing specializations for each provider can generate additional database queries.

**With prefetch_related()**
```python
providers = Provider.objects.prefetch_related(
    'specializations'
)

for provider in providers:
    print(provider.specializations.all())
```

**SQL concept**

First query:
```sql
SELECT * FROM provider;
```

Second query:
```sql
SELECT *
FROM specialization
INNER JOIN provider_specialization
ON specialization.id =
provider_specialization.specialization_id
WHERE provider_specialization.provider_id
IN (1, 2, 3);
```

Django combines the results in Python and associates the specializations with their respective providers.

## 5.3 Difference Between select_related() and prefetch_related()

| Feature | select_related() | prefetch_related() |
|---|---|---|
| Approach | SQL JOIN | Separate queries |
| Query execution | Usually one query | Usually multiple queries |
| Relationship | Single-valued | Multi-valued |
| ForeignKey | Yes | Yes, including reverse FK |
| OneToOneField | Yes | Yes |
| ManyToManyField | No | Yes |
| Data combination | Database | Python |
| Main purpose | Reduce related-object queries | Reduce related-object queries |

**Remember:**

- `select_related()` = JOIN in the database.
- `prefetch_related()` = Separate queries + Python-side matching.

---

# 6. Reverse Relationships

Django also allows accessing related records in the reverse direction.

For example, if an appointment has a ForeignKey to a patient:

```python
class Appointment(models.Model):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='appointments'
    )
```

We can retrieve all appointments of a patient.

**SQL**
```sql
SELECT *
FROM appointment
WHERE patient_id = 1;
```

**Django ORM**
```python
patient = Patient.objects.get(id=1)

patient.appointments.all()
```

We can also filter patients based on their appointments.

**SQL**
```sql
SELECT DISTINCT patient.*
FROM patient
INNER JOIN appointment
ON patient.id = appointment.patient_id
WHERE appointment.status = 'confirmed';
```

**Django ORM**
```python
Patient.objects.filter(
    appointments__status='confirmed'
).distinct()
```

---

# 7. Aggregate Functions

## 7.1 Average Age

**SQL**
```sql
SELECT AVG(age) FROM patient;
```

**Django ORM**
```python
from django.db.models import Avg

Patient.objects.aggregate(Avg('age'))
```

## 7.2 Maximum Age

**SQL**
```sql
SELECT MAX(age) FROM patient;
```

**Django ORM**
```python
from django.db.models import Max

Patient.objects.aggregate(Max('age'))
```

## 7.3 Group By

**SQL**
```sql
SELECT status, COUNT(*)
FROM appointment
GROUP BY status;
```

**Django ORM**
```python
from django.db.models import Count

Appointment.objects.values('status').annotate(
    total=Count('id')
)
```

---

# 8. ACID Properties in Django ORM

ACID represents four important properties of database transactions.

These properties help maintain data consistency and reliability when multiple database operations are performed.

ACID stands for:

1. Atomicity
2. Consistency
3. Isolation
4. Durability

Django supports database transactions through `transaction.atomic()` and other transaction-management features.

## 8.1 Atomicity

**Meaning:** All operations within a transaction should succeed together, or all should be rolled back.

For example, suppose we are booking an appointment.

Two operations are required:
1. Create an appointment.
2. Update the patient's booking-related information.

If the second operation fails, the first operation should also be rolled back when both are part of the same transaction.

**SQL**
```sql
BEGIN;

INSERT INTO appointment (patient_id, provider_id)
VALUES (1, 2);

UPDATE patient
SET age = 26
WHERE id = 1;

COMMIT;
```

If an error occurs:

```sql
ROLLBACK;
```

**Django ORM**
```python
from django.db import transaction

with transaction.atomic():

    appointment = Appointment.objects.create(
        patient_id=1,
        provider_id=2
    )

    Patient.objects.filter(id=1).update(
        age=26
    )
```

If an exception escapes the atomic block, Django rolls back the transaction.

**Key point:** Either all database operations succeed or none of them are committed.

## 8.2 Consistency

**Meaning:** A transaction must move the database from one valid state to another valid state while respecting database constraints and application rules.

For example:
- Patient email must be unique if the model specifies uniqueness.
- Appointment must reference an existing patient.
- Age must satisfy any defined database constraint.

**SQL**
```sql
ALTER TABLE patient
ADD CONSTRAINT unique_email
UNIQUE (email);
```

**Django ORM**
```python
class Patient(models.Model):
    email = models.EmailField(unique=True)
```

Django translates model constraints into database constraints through migrations.

**Key point:** Database constraints help prevent invalid data from being stored.

## 8.3 Isolation

**Meaning:** Concurrent transactions should not interfere with each other in a way that produces invalid results.

For example, two users may try to book the same provider's appointment slot simultaneously.

Transactions and database locking help manage concurrent operations.

**SQL**
```sql
BEGIN;

SELECT *
FROM appointment
WHERE id = 1
FOR UPDATE;

UPDATE appointment
SET status = 'confirmed'
WHERE id = 1;

COMMIT;
```

**Django ORM**
```python
from django.db import transaction

with transaction.atomic():

    appointment = (
        Appointment.objects
        .select_for_update()
        .get(id=1)
    )

    appointment.status = 'confirmed'
    appointment.save()
```

`select_for_update()` locks the selected rows until the transaction ends on supported databases.

**Key point:** Isolation is controlled by the database's transaction isolation level and locking behavior. Exact behavior depends on the database backend.

## 8.4 Durability

**Meaning:** Once a transaction is successfully committed, its changes are stored and should survive a system crash under the database's durability guarantees.

**SQL**
```sql
BEGIN;

UPDATE appointment
SET status = 'confirmed'
WHERE id = 1;

COMMIT;
```

**Django ORM**
```python
with transaction.atomic():

    Appointment.objects.filter(
        id=1
    ).update(status='confirmed')
```

When the atomic block completes successfully, Django commits the transaction if it is the outermost transaction.

**Key point:** Committed changes are persisted by the database according to its durability configuration.

## 8.5 ACID Summary

| Property | Meaning | Django concept |
|---|---|---|
| Atomicity | All or nothing | transaction.atomic() |
| Consistency | Valid database state | Model/database constraints |
| Isolation | Safe concurrent transactions | Transaction isolation, select_for_update() |
| Durability | Committed changes persist | Database commit |

**Important:** ACID is a set of database transaction guarantees, not four separate Django ORM methods.

---

# 9. Database Transaction Methods in Django

### transaction.atomic()

Groups multiple database operations into one transaction.

```python
from django.db import transaction

with transaction.atomic():
    # Database operations
    pass
```

### transaction.on_commit()

Executes a callback after a successful transaction commit.

```python
from django.db import transaction

with transaction.atomic():
    appointment = Appointment.objects.create(
        patient_id=1,
        provider_id=2
    )

    transaction.on_commit(
        lambda: print("Appointment successfully created")
    )
```

If the transaction rolls back, the callback is not executed.

### select_for_update()

Locks selected database rows during a transaction on supported backends.

```python
with transaction.atomic():
    appointment = Appointment.objects.select_for_update().get(
        id=1
    )
```

---

# 10. Important SQL vs Django ORM Comparison Table

| SQL concept | Django ORM equivalent |
|---|---|
| SELECT * | objects.all() |
| WHERE | filter() |
| WHERE with AND | Multiple filter conditions |
| WHERE with OR | Q objects |
| ORDER BY | order_by() |
| LIMIT | QuerySet slicing |
| COUNT() | count() |
| INSERT | create() |
| UPDATE | update() |
| DELETE | delete() |
| GROUP BY | values().annotate() |
| AVG() | Avg() |
| MAX() | Max() |
| INNER JOIN | Related-field queries / select_related() |
| Many-to-many retrieval | prefetch_related() |
| BEGIN / COMMIT | transaction.atomic() |
| ROLLBACK | Automatic rollback on exception in atomic block |
| SELECT FOR UPDATE | select_for_update() |

---

# 11. Key Takeaways

1. Django ORM is an abstraction over SQL, not a replacement for SQL.
2. ForeignKey represents a Many-to-One relationship.
3. OneToOneField represents a One-to-One relationship.
4. ManyToManyField represents a Many-to-Many relationship using an intermediate table.
5. `select_related()` uses SQL JOINs for single-valued relationships.
6. `prefetch_related()` retrieves related data separately and joins it in Python.
7. The N+1 query problem occurs when unnecessary additional database queries are executed while accessing related objects.
8. ACID properties ensure reliable database transactions.
9. `transaction.atomic()` is used to group database operations.
10. `select_for_update()` helps manage concurrent updates through row locking.

