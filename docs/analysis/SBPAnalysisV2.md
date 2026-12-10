# Stakeholder and Business Process Analysis

## Purpose and scope

The Bristol Regional Food Network is a local marketplace that helps food producers within about 20 miles of Bristol reach nearby customers more easily. For Task 1 we focused on **Use Case 1: Producer Product Listing and Inventory Management**.  

We implemented two main workflows:

1. **Product submission, validation and publication** (F1) – a producer creates a new listing, the system checks the details, verifies any organic claim, and publishes the product when everything is good.
2. **Product and seasonal availability management** (F2) – a producer can later edit an existing published product (including stock, seasonal dates and the rest of the product details). The system validates the changes, updates the database, and automatically decides whether the product should currently be available to customers.

These operational processes sit inside the wider marketplace picture shown in our strategic BPMN. The detailed Camunda BPMN models, Python workers and PostgreSQL database we built turn the business needs into concrete, automated steps with clear exception paths.

## Stakeholders

| Stakeholder | What they care about | How they take part |
|---|---|---|
| **Local producers** | A simple way to list products, keep stock and seasonal dates accurate, correct mistakes without losing good data, and understand why something wasn’t published. | Submit new products, fix validation or certification problems, and later edit published listings (stock, season and full product details). |
| **Young professionals and families** | Easy access to local food without driving around several farms or shops; clear information about origin, harvest and availability. | Browse published products and see only items that are currently in stock and in season. |
| **Community groups** | Reliable quantities and seasonal information so they can plan catering or events. | Use the marketplace listings to find suitable local suppliers. |
| **Independent restaurants and cafés** | Accurate, up-to-date product and availability data so they can order from several small producers without lots of admin. | Discover products through the shared marketplace. |
| **Marketplace operator** | A trustworthy catalogue, verified organic claims, correct availability, and a clear record of what happened. | Own the business rules; the platform (Camunda + workers + database) enforces validation, publication and updates. |
| **Payment service** | Secure handling of payments (simulated in our work). | Not part of Use Case 1, but the strategic model shows where it will sit for later order and checkout work. |

## Main business processes

| Process | What happens | Who is involved | How we implemented it |
|---|---|---|---|
| **Manage product listings and inventory** | Producer enters product details (name, description, category, price, quantity, availability dates, farm origin, optional harvest/best-before/allergens, organic claim + certificate). The marketplace validates the data, checks organic certification when claimed, and publishes the listing only when everything passes. Later the producer can update stock, seasonal dates or any other product field. Zero-stock or out-of-season products become unavailable automatically. | Producer, marketplace | F1 and F2 Camunda processes with Python workers (`submit-listing`, `validate-product`, `verify-certificate`, `publish-product`, `validate-stock-update`, `update-product-stock`, etc.) and a PostgreSQL `products` table. |
| **Browse and select products** | Customers see published products that are currently available (positive quantity and inside the availability window). Product pages show origin, harvest and other useful details. | Customer, marketplace, producers | Supported by the data and availability rules we store and maintain; full customer UI is outside Task 1 scope. |
| **Validate basket and confirm checkout** | At checkout the marketplace re-checks current stock and seasonal availability. If something is no longer available the customer is asked to adjust the basket. | Customer, marketplace, producers | Strategic model only for now; our availability rules (quantity + dates) are the foundation this will use. |
| **Create and distribute orders** | One customer order is split into producer-specific parts while keeping delivery/collection responsibilities clear. | Marketplace, customer, producers | Strategic model; not yet implemented. |
| **Process payment and commission** | Payment is sent to the (simulated) payment service. On success the order is confirmed, inventory is updated and producers are notified. The network’s 5% commission is calculated. Failures follow retry or exception paths. | Customer, marketplace, payment service, producers | Strategic model; simulated service only. |
| **Settle producer payments and retain records** | Producer payments are distributed and clear records are kept for accounting and tax. | Marketplace, producers | Strategic model; not yet implemented. |

## What we actually built (Task 1)

- **F1 – New product listing**  
  A producer submits a product. Python workers validate the data, call a mock certification service when an organic claim is made, handle corrections and retries, and finally insert a published row into PostgreSQL. Only fully valid, verified products become visible.

- **F2 – Editing an existing product**  
  A producer picks one of their published products. The form is pre-filled with the current values. They can change any field (not just quantity and dates). The same validation rules are applied. If the edit is good, one atomic database update writes all the changes. If the organic certificate changes, certification status is set back to “pending” so it can be re-checked. After the update the system reassesses whether the product is currently available (quantity > 0 and today’s date inside the availability window).

- **Shared foundations**  
  Camunda orchestrates the steps and human tasks. Python workers handle the automated work and talk to PostgreSQL. The database enforces the important constraints (non-negative quantity, valid date ranges, organic rules, etc.). Everything runs locally with Docker Compose.

## Sprint modelling notes

The strategic BPMN gives the big picture of how listings, orders and payments fit together. The two operational BPMN models (F1 and F2) show the exact tasks, gateways, correction loops and service tasks we implemented. Together they demonstrate how the stakeholder needs around trustworthy listings and accurate seasonal availability are turned into a working, automated process.
