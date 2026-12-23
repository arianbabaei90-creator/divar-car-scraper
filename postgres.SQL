CREATE TABLE cars_pg(
    token VARCHAR(100) PRIMARY KEY,
    title TEXT NOT NULL,
    model VARCHAR(100),
    year VARCHAR(50),
    mileage VARCHAR(100),
    link TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
CREATE TABLE price_pg(
    id SERIAL PRIMARY KEY,
    token VARCHAR(100) REFERENCES cars(token) ON DELETE CASCADE,
    price BIGINT NOT NULL,
    scraped_at TIMESTAMP DEFAULT NOW()
)
