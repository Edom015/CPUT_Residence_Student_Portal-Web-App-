CREATE TABLE residences (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    student_number VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    residence_id INTEGER NOT NULL REFERENCES residences(id),
    room_number VARCHAR(10) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE house_parents (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    code_hash TEXT NOT NULL
);

CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE checkins (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    registration_doc TEXT,
    residence_doc TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE checkin_items (
    checkin_id INTEGER REFERENCES checkins(id),
    item_id INTEGER REFERENCES items(id),
    PRIMARY KEY (checkin_id, item_id)
);

CREATE TABLE checkouts (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    checkout_date DATE NOT NULL,
    signature_path TEXT,
    house_parent_id INTEGER REFERENCES house_parents(id),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE checkout_items (
    checkout_id INTEGER REFERENCES checkouts(id),
    item_id INTEGER REFERENCES items(id),
    PRIMARY KEY (checkout_id, item_id)
);

CREATE TABLE storage_forms (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    terms_accepted BOOLEAN NOT NULL,
    fridge_details TEXT,
    signature_path TEXT,
    form_date DATE NOT NULL,
    house_parent_id INTEGER REFERENCES house_parents(id),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE storage_boxes (
    id SERIAL PRIMARY KEY,
    storage_form_id INTEGER REFERENCES storage_forms(id),
    box_label VARCHAR(50) NOT NULL,
    contents TEXT
);

CREATE TABLE issues (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    residence_id INTEGER REFERENCES residences(id),
    room_number VARCHAR(10) NOT NULL,
    item_id INTEGER REFERENCES items(id),
    description TEXT NOT NULL,
    picture_path TEXT,
    status VARCHAR(20) DEFAULT 'Sent',
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO residences (name) VALUES
('Freedom Square 1'), ('Freedom Square 2'), ('Anglo Residence'),
('Heroes Residence'), ('Seriti Residence'), ('MG Residence 1'),
('MG Residence 2'), ('Sacco Residence'), ('Postgrad Residence'),
('De Beers Residence');

INSERT INTO items (name) VALUES
('Table'), ('Chair'), ('Study Lamp'), ('Light'),
('Bed'), ('Mattress'), ('Trash Bin');