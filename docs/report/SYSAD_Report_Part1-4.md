> Chuyển tự động từ file `SYSAD_Report_Part 1-4_Introduction, Planning, Analysis and Design.docx`.

# Member Contributions

| **No.** | **Full name** | **Role** | **Contributions** |
|---|---|---|---|
| 1 | Tran Quoc Tuan | Leader, Architect | Authentication and user module (U1–U4) with role-based access control; recommendations and activity tracking (U11); architecture, database integration, repository, Docker and CI; testing, end-to-end scripts and non-functional requirements. |
| 2 | Tran Ngoc Tuan | Developer | Catalog and inventory module (U5, A1, A2): categories, products, variants, stock, search and filtering; UI design system and Vietnamese/English localization. |
| 3 | Nguyen The Chau | Developer | Cart, order, payment and shipping module (U6–U8, A3): shopping cart, checkout with stock reservation, VNPay/MoMo integration, run locally with simulated VNPay payments, and order tracking. |
| 4 | Le Hoang Viet | Developer | Promotion, review and report module (U9, A4, A5): discount codes, product reviews and sales reports; report consolidation, conclusion and future work, presentation slides. |

# 1. Introduction

## 1.1. Problem Definition

In today’s fast-paced e-commerce environment, traditional clothing retail management methods often fail to meet the growing demands of customers and shop owners. Many small and medium-sized clothing businesses still rely on spreadsheets, paper-based records, social media messages, or separate software tools to manage products, inventory, orders, payments, and customers. These manual methods are inefficient, error-prone, and time-consuming, unable to address the demands of modern customer.

Tasks such as managing product information, updating stock quantities, processing customer orders, tracking payments, handling deliveries, and managing customer information are often performed manually, leading to avoidable human errors such as data redundancy, incorrect inventory information, duplicate orders, delayed order processing, and difficulties in tracking sales performance. Shop owners may also have trouble managing shop inventory, identifying their customers’ preferences and purchasing behavior.

Moreover, as time passes, young and technologically savvy youths take up greater proportion of the demographic. They expect to browse products online, view detailed information such as sizes, colors, prices, and available quantities, place orders easily, and receive timely updates about their purchases. With a centralized online platform, shops can better attract younger customers and outcompeted their more old-fashioned competitors.

The need for improvement arises from the rapid growth of e-commerce, increasing customer expectations, and the growing competition among online clothing businesses. Modern clothing shop systems must provide automation, scalability, security, and a user-friendly experience. Key challenges include protecting customer and payment information, maintaining accurate inventory, efficiently processing orders, and providing useful insights on trends, customers’ demographic and preferences.

To address these issues, the proposed Online Clothing Shop Management System provides a comprehensive digital solution with core features such as product management, inventory management, online ordering, payment processing, order tracking, and customer management. The system also supports advanced features such as product recommendations, sales analytics, customer reviews, discount management, and promotional campaigns, providing significant improvements over traditional clothing retail methods.

## 1.2. Proposed Solution

To address the mentioned issues, our Online Clothing Shop Management System aims to provide a comprehensive digital platform tailored to the needs of modern clothing businesses and their customers. By leveraging modern web technologies, the system offers:

- Product Management: Tools for administrators to create, update, categorize, and manage clothing products, including information about prices, sizes, colors, images, and descriptions.
- Inventory Management: Real-time tracking of product quantities and stock availability to reduce inventory errors and prevent customers from ordering unavailable products.
- Online Shopping and Ordering: Customers can browse products, search and filter items, add products to their shopping cart, and place orders conveniently through the online platform.
- Order and Payment Management: Support for processing customer orders, recording payment information, and monitoring order statuses from confirmation to delivery.
- Customer Reviews and Feedback: Mechanisms for customers to rate and review purchased products, helping other customers make informed purchasing decisions and allowing the shop to improve its products and services.
- Sales Insights and Analytics: Dashboards that provide useful information about sales performance, popular products, revenue, customer purchasing behavior, and inventory status.
- Personalized Recommendations: Recommendation features that suggest clothing products based on customer interests, browsing behavior, and previous purchases.
- Promotion and Discount Management: Features for creating discount codes, promotional campaigns, and special offers to attract customers and increase sales.
- Order Tracking and Notifications: Customers can track their orders and receive timely notifications about order confirmation, processing, shipping, and delivery.

By addressing the limitations of traditional clothing retail and integrating these modern features, the system improves operational efficiency, enhances customer satisfaction, and provides shop owners with better control over their business. The proposed solution creates a convenient, secure, and user-focused online shopping environment while supporting the long-term growth of the clothing business.

# 2. Planning

## 2.1 Motivation

The rapid growth of e-commerce and digital shopping has significantly changed how customers discover, purchase, and interact with clothing brands. Traditional clothing stores often rely on manual processes for product management, inventory tracking, order processing, payment management, and customer communication. These methods become increasingly inefficient and errors-prone as the number of products and customers grows, resulting in inaccurate inventory information, delayed order processing, difficulties in tracking sales, and a fragmented shopping experience.

Our system seeks to overcome these weaknesses by introducing a modern, feature-rich online shopping platform. Customers can browse clothing products, search and filter items, view detailed product information, add products to their shopping cart, and place orders online. The system also allows customers to review and rate purchased products, helping other customers make better purchasing decisions.

For shop employees and managers, the system provides valuable insights into sales performance, popular products, customer purchasing behavior, and inventory status. Automated inventory management helps reduce stock-related errors, while order tracking and notifications improve communication between the shop and customers. Furthermore, the system supports promotional campaigns, discount codes, and personalized product recommendations to increase customer engagement and sales.

## 2.2 Initial System Request

### 2.2.1 Business Need

With the increasing reliance on online shopping, modern clothing shops need to meet the expectations of modern customers and shop owners in order to remain competitive. Clothing businesses need a comprehensive solution that supports online product browsing, inventory management, order processing, secure payments, customer interaction, and data-driven business decisions.

This system aims to address these challenges by providing an integrated platform for customers, shop staff, and administrators to manage products, orders, inventory, payments, reviews, and promotions. By centralizing these activities, the system can improve business efficiency while providing customers with a convenient and engaging online shopping experience.

### 2.2.2 Business Requirements

The proposed system must fulfill the following key requirements:

- Manage user accounts for different roles: Customer, Staff, and Admin.
- Allow administrators and staff to create, update, categorize, and manage clothing products.
- Manage product information, including names, descriptions, tags, prices, images, sizes, colors, and available quantities.
- Provide real-time inventory management and stock availability.
- Enable customers to browse, search, filter, and view clothing products.
- Provide shopping cart and wish-list functionality for customers.
- Enable customers to place, modify, and cancel orders according to order status.
- Support secure online payment and payment status management.
- Provide order processing, delivery status tracking, and customer notifications.
- Allow customers to rate and review purchased products.
- Provide sales reports and dashboards for administrators and staff.
- Support discount codes, promotional campaigns, and special offers.
- Provide personalized product recommendations based on customer activity and purchase history.
- Securely store and retrieve customer, product, order, and payment information.

### 2.2.3 Business Value

The system brings significant value to both the clothing business and its customers by:

- Enhancing Efficiency: Automating product management, inventory tracking, order processing, and reporting reduces manual work and administrative overhead.
- Improving Customer Experience: Customers can conveniently browse products, place orders, make payments, and track deliveries through a single online platform.
- Increasing Sales: Product recommendations, promotions, discount codes, and personalized shopping features can encourage customers to make additional purchases.
- Improving Business Decisions: Sales dashboards and analytics provide administrators with useful information about revenue, popular products, inventory levels, and customer behavior.
- Reducing Inventory Errors: Real-time inventory updates help prevent overselling, incorrect stock information, and unnecessary inventory management problems.
- Strengthening Customer Engagement: Product reviews, feedback, wishlists, and personalized recommendations help build long-term relationships with customers.

### 2.2.4 Special Issues or Constraints

- Scalability: The system must support an increasing number of customers, products, orders, and transactions without significant performance degradation.
- Security: Strong security measures are required to protect sensitive information such as customer accounts, addresses, passwords, and payment-related data.
- System Usability: The interface should be intuitive and easy to use for customers, staff, and administrators, including users with limited technical knowledge.
- Availability: The online shop should be available continuously so that customers can browse and purchase products at any time.
- Data Accuracy: Product prices, inventory quantities, order information, and payment statuses must remain accurate and consistent across the system.
- Responsive Design: The platform should provide a consistent shopping experience across desktop computers, tablets, and mobile devices.

## 2.3 Feasibility Analysis

This section evaluates the practicality and potential success of the Online Clothing Shop Management System across five key dimensions: technical, operational, economic, legal, and market feasibility.

### 2.3.1 Technical Feasibility

The project is entirely technically feasible by leveraging well-established modern web technologies and frameworks. Key technical aspects include:

- Technology Stack Availability: The system can be built using robust frameworks (e.g., React or Vue.js for a responsive frontend, and Node.js, Python, or Java Spring Boot for the backend). Relational databases like MySQL or PostgreSQL will efficiently handle complex queries related to products, users, and orders.
- Infrastructure and Scalability: Utilizing cloud-based hosting platforms (such as AWS, Google Cloud, or Azure) ensures the system can scale dynamically to handle high traffic volumes during promotional campaigns or seasonal sales without performance degradation.
- System Integration: The platform can seamlessly integrate with third-party APIs for essential services, including secure payment gateways (e.g., VNPay, Stripe, MoMo), shipping/tracking providers, and automated email/SMS notification services.
- Containerization: Using Docker will standardize the development and deployment environments, ensuring that all system components operate synchronously and consistently across local and production servers.
- Advanced Features Risk Management: Core e-commerce functions carry low technical risk. Personalized recommendations depend on collected customer activity, so their development is scheduled in a later sprint (Sprint 7) after the core system is stable.

### 2.3.2 Operational Feasibility

The system is designed to integrate smoothly into the daily operations of a clothing retail business, significantly improving workflow efficiency:

- Ease of Use: The system features role-based dashboards with intuitive interfaces. Customers enjoy a seamless shopping and checkout experience, while staff and administrators can manage inventory and orders without requiring specialized IT skills.
- Process Automation: By automating inventory tracking and order processing, the system eliminates traditional manual data entry errors. Real-time stock updates prevent overselling, reducing customer dissatisfaction and administrative overhead.
- System Availability and Maintenance: The cloud-hosted online platform ensures 24/7 availability for customers. Maintenance efforts are streamlined through comprehensive documentation, automated backups, and containerized deployment, ensuring minimal downtime during updates.
- Adaptability: The transition from manual spreadsheets or social media messaging to a centralized digital system is straightforward, requiring minimal training time for existing staff.

### 2.3.3 Economic Feasibility

An evaluation of costs versus benefits indicates a strong economic rationale for developing the system:

- Development Costs: The initial investment involves the 8-sprint Agile development cycle. Costs are kept in check by utilizing open-source or cost-effective CASE tools (e.g., MySQL Workbench, Trello/Jira, Draw.io) and leveraging open-source programming frameworks.
- Operational Costs: Recurring expenses will primarily consist of cloud hosting fees, domain registration, and transaction fees from payment gateways, which scale predictably with business growth.
- Revenue Generation: The platform directly drives revenue growth by providing 24/7 shopping access, breaking geographical barriers, and utilizing personalized recommendations and promotional campaigns to increase the average order value.
- Return on Investment (ROI): The system reduces long-term administrative labor costs and minimizes financial losses associated with inventory mismanagement. The break-even point is expected to be reached quickly due to the high-profit margins typical in the clothing retail sector and the elimination of third-party marketplace commission fees.

### 2.3.4 Legal & Regulatory Feasibility

The system architecture and business processes are designed to comply with local and international digital commerce regulations:

- Data Privacy and Protection: The platform will implement stringent security protocols (such as SSL/HTTPS encryption and hashed passwords) to protect sensitive user data, complying with data privacy regulations (e.g., Personal Data Protection decrees).
- E-commerce Compliance: The business will operate in accordance with e-commerce laws, which includes clearly displaying Terms of Service, Privacy Policies, and transparent Return and Refund policies to users before checkout.
- Payment Security: Instead of storing sensitive credit card or banking information on local servers, the system will use trusted, PCI-DSS compliant third-party payment gateways to process transactions securely.
- Intellectual Property: The system will ensure that all uploaded product images, branding elements, and content comply with copyright laws.

### 2.3.5 Market Feasibility

The system aligns perfectly with current market trends and consumer expectations in the fashion retail industry:

- Target Audience Alignment: The primary demographic comprises young, tech-savvy consumers who prefer online shopping. The system caters exactly to their expectations for fast browsing, detailed filtering, mobile responsiveness, and transparent order tracking.
- Competitive Advantage: While many small clothing shops rely entirely on social media or shared e-commerce marketplaces (where they blend in with thousands of competitors), having a dedicated, professional online store strengthens brand identity and builds trust.
- Unique Selling Propositions (USPs): Advanced features like personalized recommendations provide an interactive and tailored shopping experience, setting the store apart from standard retail competitors.
- Customer Retention: Interactive tools such as customer reviews, wishlists, and loyalty discount codes foster a sense of community and encourage repeat purchases, ensuring long-term market viability.

## 2.4 Initial Project Plan

The plan defines the scope, development approach, staffing requirements, and supporting tools for Online Clothing Shop Management System. Based on the business requirements identified in Section 2.2, the system is designed to support product management, inventory management, online shopping, order and payment processing, customer interaction, sales analytics, personalized recommendations, and promotional management.

The project adopts an Agile development approach to facilitate iterative development, continuous testing, and regular refinement of system requirements. The initial plan focuses on establishing a manageable development scope while ensuring that the core business functions can be implemented and integrated into a coherent system.

### 2.4.1 Project Scope Estimation

The project has a moderate scope, as the proposed system integrates multiple functional areas required for the operation of an online clothing business. The main functions included in the initial project scope are as follows:

- User and Role Management: Support different system roles, including customers, staff, and administrators, with appropriate access privileges.
- Product Management: Enable staff and administrators to create, update, categorize, and manage product information, including names, descriptions, tags, prices, images, sizes, colors, and available quantities.
- Inventory Management: Maintain and update product inventory based on product availability and transactions.
- Product Browsing and Search: Allow customers to browse products and search or filter products according to relevant attributes.
- Shopping Cart and Wishlist: Allow customers to add products to a shopping cart and maintain a wishlist for products of interest.
- Order Management: Support order creation, modification, cancellation, and status management throughout the purchasing process.
- Payment Management: Provide online payment processing and maintain payment status information associated with orders.
- Order Tracking and Notifications: Provide customers with order status updates and relevant notifications throughout order processing and delivery.
- Review and Rating: Allow customers to provide feedback and ratings for purchased products.
- Sales Analytics: Provide sales reports and dashboards to support business monitoring and decision-making.
- Promotion and Discount Management: Support the creation and management of promotional programs and discount codes.
- Personalized Product Recommendation: Recommend products based on customer activity and purchase history.


Considering the number of functional modules and their interdependencies, the initial project schedule is estimated at approximately eight development sprints, with each sprint lasting around two weeks. The proposed schedule is organized as follows:

- Sprint 1 - Project Inception and Requirements: Conduct project inception, analyze business requirements, define the initial system scope, and establish the preliminary system architecture.
- Sprints 2-4 - Core System Development: Develop the core modules, including user and role management, product management, inventory management, product browsing and search, shopping cart, and wishlist.
- Sprints 5-6 - Transaction and Customer Features: Implement order management, payment management, order tracking, notifications, product reviews and ratings, and promotion and discount management.
- Sprint 7 - Advanced Features: Develop and integrate personalized product recommendation functionality.
- Sprint 8 - Testing, Integration, and Deployment: Perform system integration, functional testing, debugging, performance verification, and deployment preparation.

This schedule provides an initial estimation rather than a fixed implementation commitment. The actual duration of individual tasks may be adjusted according to technical complexity, integration dependencies, testing results, and changes identified during development.

### 2.4.2 Staffing Plan

The project is carried out by a team of four members. Work is divided by functional module (vertical slices): each member owns a group of use cases end to end, including the related Model, Controller and View classes, database tables, API endpoints, screens and tests. This reduces conflicts between members and makes responsibilities clear. In addition, each member takes one cross-cutting role that serves the whole team.

| **Member** | **Role** | **Responsibilities** |
|---|---|---|
| Tran Quoc Tuan | Team Leader, System Architect; QA | Authentication and user module (U1-U4): user, user_session, role-based access control and route guards. Personalized recommendation (U11) and customer activity tracking. Repository, Docker, CI, overall ERD, integration and deployment. Test plan, end-to-end tests and verification of the non-functional requirements. |
| Tran Ngoc Tuan | Developer: Catalog and Inventory | Product catalog and inventory module (U5, A1, A2): category, product, product variant, inventory, search and filter. Shared UI design system and Vietnamese/English localization. |
| Nguyen The Chau | Developer: Order and Payment | Cart, order, payment and shipping module (U6-U8, A3): shopping cart, order placement with stock reservation, VNPay/MoMo integration with simulated VNPay payments in the local demo, order tracking and notifications. |
| Le Hoang Viet | Developer: Promotion and Reporting; Documentation | Promotion, review and report module (U9, A4, A5): discount codes, product reviews and sales dashboard. Compiles the documentation and the final report. |

Responsibilities are organized according to the phases of the development life cycle:

**Detailed Design Phase:**

- **All members** - Produce the detailed design of their own module: database migration, API specification, mapping between sequence diagrams and class methods, front-end component tree and test cases.
- **Tran Quoc Tuan** - Designs authentication, session handling and the RBAC matrix, merges the overall ERD of the 16 tables, writes the overall test plan and reviews the security design.
- **Nguyen The Chau and Tran Ngoc Tuan** - Design the order state machine and the transaction that reserves stock when an order is created.

**Development Phase:**

- Every member implements the back-end API and the screens of the module they own, following the MVC architecture in Section 4.1.
- **Tran Quoc Tuan** - Integrates the modules daily, resolves conflicts and reviews pull requests.
- **Tran Ngoc Tuan** - Builds the shared UI components so that all 16 screens have a consistent look and responsive layout.
- **Nguyen The Chau** - Integrates third-party services: the VNPay and MoMo payment gateways.

**Testing and Deployment Phase:**

- **Tran Quoc Tuan** - Runs the test plan, checks the non-functional requirements (response time, security), runs the system locally with Docker and sets up daily database backups.
- **Tran Ngoc Tuan and Nguyen The Chau** - Test search performance and the payment flows, including failed payments and concurrent purchases of the last item in stock.
- **Le Hoang Viet** - Finalizes the report, references and presentation slides.

### 2.4.3 CASE Tools

The project uses the following tools to support system analysis, database design, project management, and local execution:

- UML Modeling: Draw.io or StarUML for designing system diagrams.
- Database Design: MySQL Workbench for database schema design and management.
- Project Management: Trello or Jira for task and sprint management.
- Containerization: Docker for running and managing the system components in a local environment.

# 3. Analysis

## 3.1 General Use cases Diagram

![](media/image01.png)

*Figure 3.1: General use case diagram of the Online Clothing Shop Management System*

The diagram above depicts the general use case diagram for the Online Clothing Shop Management System. It has six actors: Guest, Registered User, Customer, Staff, Admin and the External Payment System. Actor generalization shows which use cases are inherited: Registered User specializes Guest, Customer and Staff specialize Registered User, and Admin specializes Staff.

- Guest: A visitor who has not logged in. A guest can register, log in, browse and search clothing products (filtering by category, size, color or price), view product details and receive product recommendations.
- Registered User (abstract): Any account holder who has logged in. In addition to the Guest use cases, a registered user can log out and update the profile.
- Customer: A registered user who purchases clothing. A customer can manage the shopping cart, place orders and make payments, track orders and submit product reviews.
- Staff: An employee responsible for daily shop operations. Staff can manage products, manage inventory and process customer orders.
- Admin: The administrator of the system. An admin inherits all Staff use cases and can also manage promotions and view sales reports.
- External Payment System: Represents a third-party payment service integrated with the online shop. It processes payment requests and returns transaction results so that the shop can update payment statuses accordingly.

This use case diagram serves as an overview of the interactions between the system’s actors and its primary functionalities.

## 3.2 Use case Details

### 3.2.1 Customer and User Use Cases

#### U1: Register

| **Use case code** | U1 | **Use case name** | Register |
|---|---|---|---|
| **Actor** | Guest |  |  |
| **Usage** | Create a new account |  |  |
| **Activation Event** | User selects “Register” |  |  |
| **Preconditions** | The account must not have been created |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | User | Select “Register” |
|  | 2 | System | Present a registration form |
|  | 3 | User | Fill out required information |
|  | 4 | System | Validates the submitted information and checks whether the email is already registered |
|  | 5 | System | Creates the account if the information is valid |
|  | 6 | System | Displays a registration success message and redirects the user to the login page |
| **Postconditions** | The user account is created, and they can log in and access appropriate functionality based on their role |  |  |

#### U2: Log in

| **Use case code** | U2 | **Use case name** | Log in |
|---|---|---|---|
| **Actor** | Guest |  |  |
| **Usage** | Authenticate a registered user to access the system |  |  |
| **Activation Event** | User selects "Log In" |  |  |
| **Preconditions** | The user must already be registered and have an active account |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | User | Select “Log In” |
|  | 2 | System | Present a login form |
|  | 3 | User | Enter their username/email and password |
|  | 4 | System | Validates the credentials |
|  | 5.1 | System | If successful, logs in the user and<br>displays their dashboard |
|  | 5.2 | System | If unsuccessful, displays an error message and allows the user to try again |
| **Postconditions** | The user is authenticated, and their dashboard is displayed based on their role |  |  |

#### U3: Log out

| **Use case code** | U3 | **Use case name** | Log out |
|---|---|---|---|
| **Actor** | Registered User |  |  |
| **Usage** | Safely terminate a user’s session in the system |  |  |
| **Activation Event** | User selects “Log out” |  |  |
| **Preconditions** | The user must already be logged in to the valid active account |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | User | Select "Log out" |
|  | 2 | System | Presents confirm logout form |
|  | 3 | User | User confirms logout |
|  | 4 | System | Terminate user session |
|  | 5 | System | Update user status |
|  | 6 | System | Redirect to login page |
| **Postconditions** | The user’s session is terminated, and they are securely logged out of the system. All session-related data (e.g., authentication tokens, cookies) is cleared |  |  |

#### U4: Update profile

| **Use case code** | U4 | **Use case name** | Update profile |
|---|---|---|---|
| **Actor** | Registered User |  |  |
| **Usage** | Allow logged-in users to view and update their personal account information |  |  |
| **Activation Event** | User selects “Edit Profile” from the account menu |  |  |
| **Preconditions** | The user must already be logged in to a valid active account |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | User | Selects “Edit Profile” from the account menu |
|  | 2 | System | Retrieves and displays the profile form with the user’s current information |
|  | 3 | User | Updates information such as full name, phone number, shipping address, or avatar |
|  | 4 | User | Selects “Save” to submit the changes |
|  | 5 | System | Validates the submitted information; if any field is invalid, displays an error message and asks the user to correct it |
|  | 6 | System | Saves the changes and displays a success message |
| **Postconditions** | The updated profile information is saved and reflected in the system |  |  |

#### U5: Browse and search product

| **Use case code** | U5 | **Use case name** | Browse and search product |
|---|---|---|---|
| **Actor** | Guest, Customer |  |  |
| **Usage** | Enables users to discover clothing products available in the shop |  |  |
| **Activation Event** | The user opens the product catalog or enters a search query |  |  |
| **Preconditions** | The online shop is accessible and product information is available |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | User | Opens the product catalog |
|  | 2 | System | Displays available products and categories |
|  | 3 | User | Enters keywords or selects filters such as category, size, color, and price range |
|  | 4 | System | Searches the product database and applies the selected filters |
|  | 5 | System | Displays matching products, including images, prices, and availability |
|  | 6 | User | Selects a product to view its details |
|  | 7 | System | Displays the product description, sizes, colors, price, and stock information |
| **Postconditions** | The user can view the list of products matching the selected keywords and filters, and the details of the selected product. No product data is changed. |  |  |

#### U6: Manage shopping cart

| **Use case code** | U6 | **Use case name** | Manage shopping cart |
|---|---|---|---|
| **Actor** | Customer |  |  |
| **Usage** | Add products to the cart, update quantities, or remove items before checkout |  |  |
| **Activation Event** | Customer selects “Add to Cart” or opens the shopping cart |  |  |
| **Preconditions** | The customer can access the shop; selected products exist in the catalog |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | Customer | Opens a product page and selects a size, color, and quantity |
|  | 2 | Customer | Selects “Add to Cart” |
|  | 3 | System | Checks product availability and validates the selected options |
|  | 4 | System | Adds the item to the cart and updates the cart total |
|  | 5 | Customer | Views the cart and changes quantities or removes items if needed |
|  | 6 | System | Recalculates the subtotal and displays the updated cart |
| **Postconditions** | The shopping cart contains the customer’s selected available products and the latest quantities and totals |  |  |

#### U7: Place order and make payment

| **Use case code** | U7 | **Use case name** | Place order and make payment |
|---|---|---|---|
| **Actor** | Customer, External Payment System |  |  |
| **Usage** | Submit an order and pay for the selected clothing products |  |  |
| **Activation Event** | Customer selects “Checkout” from the shopping cart |  |  |
| **Preconditions** | The cart contains valid items; the customer provides shipping details and selects an available payment method |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | Customer | Reviews the cart and proceeds to checkout |
|  | 2 | System | Requests shipping address, contact details, and payment method |
|  | 3 | Customer | Confirms the order information and submits the order |
|  | 4 | System | Validates stock, calculates the final total, and creates a pending order |
|  | 5 | System | Returns the payment URL and redirects the customer to the payment page |
|  | 6 | External Payment System | Processes the payment and sends a signed IPN callback to the system |
|  | 7 | System | Verifies the callback; on success confirms the order, commits the stock and removes the purchased items from the cart |
|  | 8 | System | Queries the payment status and displays the order confirmation or a payment failure message |
| **Postconditions** | A confirmed order is recorded with its payment status; failed payments are reported and the customer can retry when supported |  |  |

#### U8: Track order

| **Use case code** | U8 | **Use case name** | Track order |
|---|---|---|---|
| **Actor** | Customer |  |  |
| **Usage** | View the current status and delivery progress of an order. |  |  |
| **Activation Event** | Customer selects “My Orders” and opens an order. |  |  |
| **Preconditions** | The customer is logged in and the order belongs to that customer. |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | Customer | Opens the order history. |
|  | 2 | System | Displays the customer’s orders and their current statuses. |
|  | 3 | Customer | Selects an order to view its details. |
|  | 4 | System | Retrieves the order, shipment, and tracking information. |
|  | 5 | System | Displays the latest status and available delivery details. |
| **Postconditions** | The customer can view the latest available status and tracking information for the selected order |  |  |

#### U9: Submit product review

| **Use case code** | U9 | **Use case name** | Submit product review |
|---|---|---|---|
| **Actor** | Customer |  |  |
| **Usage** | Submit a rating and written feedback about a purchased product |  |  |
| **Activation Event** | Customer selects “Write a Review” on a product or order page |  |  |
| **Preconditions** | The customer is logged in; the product exists; review eligibility rules are satisfied. |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | Customer | Opens the review form for a product |
|  | 2 | System | Displays the rating and comment fields |
|  | 3 | Customer | Enters a rating and optional written feedback |
|  | 4 | Customer | Submits the review |
|  | 5 | System | Validates the review and checks applicable review rules |
|  | 6 | System | Saves the review and displays a confirmation message |
| **Postconditions** | The review is saved and associated with the product and customer, subject to any moderation rules |  |  |

#### U11: Receive personalized product recommendation

| **Use case code** | U11 | **Use case name** | Receive personalized product recommendation |
|---|---|---|---|
| **Actor** | Guest, Customer |  |  |
| **Usage** | Provide product recommendations based on available customer activity and purchase history |  |  |
| **Activation Event** | The user opens the homepage or recommendation section |  |  |
| **Preconditions** | Product information is available in the system<br>The recommendation feature is operational<br>Relevant customer activity or purchase history is available if required by the recommendation method |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | User | Opens the homepage or recommendation section |
|  | 2 | System | Retrieves available product information and relevant customer data |
|  | 3 | System | Generates a list of recommended products |
|  | 4 | System | Displays the recommended products to the user |
|  | 5 | User | Selects a recommended product |
|  | 6 | System | Displays the selected product's details |
| **Postconditions** | The user can view personalized recommendations and access the details of recommended products |  |  |

### 3.2.2 Staff and Admin Use Cases

#### A1: Manage products

| **Use case code** | A1 | **Use case name** | Manage products |
|---|---|---|---|
| **Actor** | Staff, Admin |  |  |
| **Usage** | Create, view, edit, or deactivate product listings |  |  |
| **Activation Event** | Staff or admin opens the product management page |  |  |
| **Preconditions** | The actor is authenticated and has permission to manage products |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | Staff/Admin | Opens product management |
|  | 2 | System | Displays the product list and available actions |
|  | 3 | Staff/Admin | Chooses to add a product or edit an existing product |
|  | 4 | System | Displays the product form |
|  | 5 | Staff/Admin | Enters or updates name, description, price, images, sizes, colors, and category |
|  | 6 | System | Validates the submitted product information |
|  | 7 | System | Saves the changes and refreshes the product list |
| **Postconditions** | Valid product information is stored and reflected in the shop catalog |  |  |

#### A2: Manage inventory

| **Use case code** | A2 | **Use case name** | Manage inventory |
|---|---|---|---|
| **Actor** | Staff, Admin |  |  |
| **Usage** | Maintain accurate stock quantities for product variants |  |  |
| **Activation Event** | Staff or admin opens inventory management or updates stock |  |  |
| **Preconditions** | The actor is authenticated and has inventory-management permission |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | Staff/Admin | Opens the inventory page and selects a product variant |
|  | 2 | System | Displays the current stock quantity |
|  | 3 | Staff/Admin | Enters a stock adjustment or updated quantity |
|  | 4 | System | Validates the quantity and records the inventory change |
|  | 5 | System | Updates product availability shown to customers |
|  | 6 | System | Displays a confirmation of the update |
| **Postconditions** | Inventory quantities and product availability are updated in the system. |  |  |

#### A3: Process orders

| **Use case code** | A3 | **Use case name** | Process orders |
|---|---|---|---|
| **Actor** | Staff, Admin |  |  |
| **Usage** | Review orders and update their processing and delivery statuses |  |  |
| **Activation Event** | Staff or admin opens the order management page |  |  |
| **Preconditions** | The actor is authenticated and has permission to process orders |  |  |
| Main Event Flow | **Index** | **Done by** | **Action** |
|  | 1 | Staff/Admin | Opens the order list |
|  | 2 | System | Displays orders with payment and fulfillment statuses |
|  | 3 | Staff/Admin | Selects an order and reviews its details |
|  | 4 | Staff/Admin | Confirms the order can be processed and updates its status |
|  | 5 | System | Validates the status transition and saves the update |
|  | 6 | System | Updates the order record and, where configured, notifies the customer |
| **Postconditions** | The order status is updated and the customer can see the latest available progress |  |  |

#### A4: Manage promotions

| **Use case code** | A4 | **Use case name** | Manage promotions |
|---|---|---|---|
| **Actor** | Admin |  |  |
| **Usage** | Create, edit, activate, or deactivate discounts and promotional campaigns |  |  |
| **Activation Event** | Admin opens promotion management |  |  |
| **Preconditions** | The admin is authenticated and has permission to manage promotions |  |  |
| **Main Event Flow** | **Index** | **Done by** | **Action** |
|  | 1 | Admin | Opens the promotion management page |
|  | 2 | System | Displays existing promotions and available actions |
|  | 3 | Admin | Creates or selects a promotion to edit |
|  | 4 | Admin | Enters discount value, validity period, eligibility, and applicable products |
|  | 5 | System | Validates the promotion settings and checks the date range |
|  | 6 | System | Saves the promotion and updates its active status |
| **Postconditions** | The promotion is stored and applied to eligible orders during its configured validity period |  |  |

#### A5: View sales reports

| **Use case code** | A5 | **Use case name** | View sales reports |
|---|---|---|---|
| **Actor** | Admin |  |  |
| **Usage** | Review sales performance and order-related business metrics |  |  |
| **Activation Event** | Admin opens the sales reports or analytics page |  |  |
| **Preconditions** | The admin is authenticated and has reporting permission; relevant transaction data exists |  |  |
| Main Event Flow | **Index** | **Done by** | **Action** |
|  | 1 | Admin | Opens the reports page |
|  | 2 | System | Displays available report types and date filters |
|  | 3 | Admin | Selects a report and specifies the reporting period |
|  | 4 | System | Retrieves relevant order and payment data |
|  | 5 | System | Calculates and displays sales totals and other available metrics |
|  | 6 | Admin | Reviews the results and adjusts filters if needed |
| **Postconditions** | The admin can view sales information for the selected period to support business decisions |  |  |

## 3.3 Activity Diagrams

The following activity diagrams describe the flow of actions for each use case detailed in Section 3.2. Each diagram is divided into swimlanes that show whether an action is performed by the actor, the system, or an external system. Decision nodes represent alternative flows, such as invalid input or failed payments, and indicate where the flow returns after an error message is displayed.

### 3.3.1 Customer and User Use Cases

#### U1: Register

![](media/image02.png)

#### U2: Log in

![](media/image03.png)

#### U3: Log out

![](media/image04.png)

#### U4: Update profile

![](media/image05.png)

#### U5: Browse and search product

![](media/image06.png)

#### U6: Manage shopping cart

![](media/image07.png)

#### U7: Place order and make payment

![](media/image08.png)

#### U8: Track order

![](media/image09.png)

#### U9: Submit product review

![](media/image10.png)

#### U11: Receive personalized product recommendation

![](media/image12.png)

### 3.3.2 Staff and Admin Use Cases

#### A1: Manage products

![](media/image13.png)

#### A2: Manage inventory

![](media/image14.png)

#### A3: Process orders

![](media/image15.png)

#### A4: Manage promotions

![](media/image16.png)

#### A5: View sales reports

![](media/image17.png)

## 3.4 Sequence Diagrams

The following sequence diagrams show the realization of each use case using UML boundary, control, and entity lifelines. Boundary objects represent the user interface, control objects coordinate the use-case logic, and entity objects represent persistent business data. Actors communicate through boundary objects, which delegate processing to control objects; control objects access entity objects as required.

### 3.4.1 Customer and User Use Cases

#### U1: Register

![](media/image18.png)

#### U2: Log in

![](media/image19.png)

#### U3: Log out

![](media/image20.png)

#### U4: Update profile

![](media/image21.png)

#### U5: Browse and search product

![](media/image22.png)

#### U6: Manage shopping cart

![](media/image23.png)

#### U7: Place order and make payment

![](media/image24.png)

#### U8: Track order

![](media/image25.png)

#### U9: Submit product review

![](media/image26.png)

#### U11: Receive personalized product recommendation

![](media/image28.png)

### 3.4.2 Staff and Admin Use Cases

#### A1: Manage products

![](media/image29.png)

**<br>**

#### A2: Manage inventory

![](media/image30.png)

**<br>**

#### A3: Process orders

![](media/image31.png)

**<br>**

#### A4: Manage promotions

![](media/image32.png)

**<br>**

#### A5: View sales reports

![](media/image33.png)

## 3.5 Non-functional Requirements

Besides the functional requirements described by the use cases, the Online Clothing Shop Management System must also satisfy the following non-functional requirements. These requirements refine the constraints identified in Section 2.2.4 and the feasibility analysis in Section 2.3.

**Performance Requirements:**

- The system should support at least 1,000 concurrent users under normal operation and handle traffic peaks during promotional campaigns and seasonal sales without significant performance degradation; cloud scaling is left for a future deployment.
- Product listing, search, and filtering results should be returned within 2 seconds for 95% of requests under normal load.
- Inventory quantities and product availability must be updated in real time after each order, payment result, or stock adjustment, so that customers do not see outdated stock information.
- Order submission and payment status updates should be processed within 5 seconds, excluding the processing time of the external payment system.
- Personalized product recommendations should be displayed within 2 seconds of opening the homepage.

**Operational Requirements:**

- The online shop must be available 24/7 with at least 99.5% monthly uptime; planned maintenance should be scheduled during low-traffic hours and announced to users in advance.
- The interface must be responsive and provide a consistent shopping experience on desktop computers, tablets, and mobile devices, and must support the latest versions of common browsers (Chrome, Safari, Firefox, and Edge).
- The system must integrate with the VNPay and MoMo payment gateways through their APIs; the local demo uses simulated VNPay payments. Carrier names and tracking numbers are entered by staff.
- Product prices, inventory quantities, order information, and payment statuses must remain accurate and consistent across the system; stock must be reserved within a single transaction when an order is created to prevent overselling.
- System components should be containerized with Docker to ensure consistent deployment, and the database must be backed up automatically every day so that data can be restored after a failure.
- Staff and administrators should be able to perform routine tasks, such as updating products, adjusting stock, and processing orders, without specialized IT knowledge.

**Security Requirements:**

- User passwords must be hashed with a strong, industry-standard algorithm (e.g., bcrypt) and must never be stored in plain text.
- All communication between clients and the server must be encrypted using HTTPS (SSL/TLS), and sensitive personal data such as addresses and phone numbers must be protected in storage.
- The system must enforce role-based access control (RBAC) for the Customer, Staff, and Admin roles; for example, only administrators can manage promotions and view sales reports.
- Card and bank account details must not be stored on the system’s servers; all payments must be processed through PCI-DSS compliant payment gateways.
- User sessions must expire after a period of inactivity and must be fully invalidated when the user logs out.
- All user input must be validated on the server side to prevent common attacks such as SQL injection and cross-site scripting (XSS).

**Cultural and Political Requirements:**

- The interface should support Vietnamese and English, display prices in Vietnamese Dong (VND), and use local date, phone number, and address formats.
- Product size information should follow common Vietnamese and international sizing standards and be accompanied by a size chart.
- The system must comply with applicable Vietnamese regulations on e-commerce and personal data protection, including clearly displaying the Terms of Service, Privacy Policy, and Return and Refund policies before checkout.
- Product images, descriptions, and promotional content must respect copyright and avoid content that is culturally offensive or inappropriate.
- The platform should follow accessibility guidelines such as WCAG 2.1 so that users with disabilities can browse and purchase products.

# 4. Design

## 4.1 Architecture Design

### 4.1.1 Package Diagram

Our project is constructed based on **MVC** Architecture.

![](media/image34.png)

*Figure 4.1: MVC Package Diagram*

**MVC** abbreviates **Model-View-Controller**. This architecture helps divide the Front-end and Back-end into separate parts, so that they can be updated and managed independently without any conflicts.

- **Model** encapsulates the core business logic and data management of the platform. Operating independently from the user interface, it governs database interactions, data validation, and domain rules across the online clothing shop—handling user profiles, product catalogs, real-time stock levels, shopping carts, orders, payments, shipments, promotions, reviews, and customer activity.
- **View** serves as the user-facing presentation layer, rendering system data visually and collecting inputs from visitors, customers, and staff. It comprises all front-end screens, forms, and interactive elements—such as the product catalog, item detail page, shopping cart, checkout flow, order tracking views, and administrative management portals.
- **Controller** connects the Model and the View. It processes user actions (e.g. form submissions, and filter selections), interacts with the Model and external services (such as the External Payment System and Notification Service) to handle data, and updates the View if so. Consequently, the application can respond to user input while separation of concern is ensured.

### 4.1.2 Detailed Package Diagram

#### 4.1.2.1 Model Package

![](media/image35.png)

*Figure 4.2: Detailed UML Class Diagram of the Model Package*

#### 4.1.2.2 View Package

![](media/image36.png)

*Figure 4.3: Detailed UML Class Diagram of the View Package*

#### 4.1.2.3 Controller Package

![](media/image37.png)

*Figure 4.4: Detailed UML Class Diagram of the Controller Package*

## 4.2 Class Specification Design

### 4.2.1 Model Package

The Model package contains the entities that store and manage the data of the system, as shown in Figure 4.2. M_Customer, M_Staff and M_Admin are specializations of M_User that correspond to the actors in Section 3.1; they are stored in the same user table and are distinguished by the role attribute.

The method names of the Model classes match the messages sent to the entity lifelines in the sequence diagrams of Section 3.4. Each entity lifeline in those diagrams is realized by the Model classes listed below.

| **Lifeline in Section 3.4** | **Realized by** |
|---|---|
| UserDatabase | M_User |
| UserSession | M_UserSession |
| ProductDatabase | M_Product, M_ProductVariant, M_Category |
| InventoryDatabase | M_Inventory |
| CartDatabase | M_ShoppingCart, M_CartItem |
| OrderDatabase | M_Order, M_OrderItem |
| PaymentDatabase | M_Payment |
| ShipmentDatabase | M_Shipment |
| PromotionDatabase | M_Promotion |
| ReviewDatabase | M_Review |
| CustomerData | M_CustomerActivity |
| PaymentGateway, NotificationService | External systems (boundary); no model class |

#### 4.2.1.1 Class M_User

**Description:** Stores the account of every registered user (customer, staff member or administrator), including login credentials, profile information, role and account status.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| user_id | string | private | Unique identifier of the account. |
| username | string | private | Unique username chosen at registration and usable for login. |
| email | string | private | Unique email address used for login and notifications. |
| password_hash | string | private | One-way hash of the password; the plain password is never stored. |
| full_name | string | private | Full name of the user, maintained through Update profile. |
| phone_number | string | private | Contact phone number of the user. |
| shipping_address | string | private | Default shipping address used to pre-fill checkout. |
| avatar | string | private | Location of the user's avatar image. |
| role | string | private | Account role: CUSTOMER, STAFF or ADMIN. |
| status | string | private | Account status: ACTIVE or INACTIVE. |
| created_at | datetime | private | Date and time when the account was created. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| findByEmail() | email | User/None | public | Looks up an account by email to check that the email is not already registered (U1). |
| createAccount() | user_data | Success/Failure | public | Saves a newly registered account (U1). |
| findUser() | email or user_id | User record | public | Retrieves an account for login (U2) or for displaying the profile (U4). |
| updateUser() | user_id, data | Success/Failure | public | Saves the profile changes submitted through Update profile (U4). |
| updatePassword() | user_id, password_hash | Success/Failure | public | Replaces the stored password hash. |
| updateStatus() | user_id, status | Success/Failure | public | Updates the account status. |

#### 4.2.1.2 Class M_Customer

**Description:** Specialization of M_User for accounts with the CUSTOMER role. It adds no stored attributes; it groups the operations available only to registered customers. It inherits all attributes and methods of M_User.

Attributes:

No additional attributes; all attributes are inherited from M_User.

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| manageCart() | user_id | Cart | public | Gives access to the customer's shopping cart (U6). |
| placeOrder() | user_id, order_data | order_id | public | Starts checkout for the items in the cart (U7). |
| trackOrder() | user_id, order_id | Order status | public | Gives access to the status of the customer's own orders (U8). |
| submitReview() | user_id, review_data | Success/Failure | public | Submits a review for a purchased product (U9). |

#### 4.2.1.3 Class M_Staff

**Description:** Specialization of M_User for accounts with the STAFF role, grouping the daily shop operations. It inherits all attributes and methods of M_User.

Attributes:

No additional attributes; all attributes are inherited from M_User.

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| manageProducts() | user_id | Product list | public | Gives access to product management (A1). |
| manageInventory() | user_id | Inventory list | public | Gives access to inventory management (A2). |
| processOrders() | user_id | Order list | public | Gives access to order processing (A3). |

#### 4.2.1.4 Class M_Admin

**Description:** Specialization for accounts with the ADMIN role. An administrator has every staff operation plus promotion management and sales reporting. It inherits all attributes and methods of M_Staff.

Attributes:

No additional attributes; all attributes are inherited from M_Staff.

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| managePromotions() | user_id | Promotion list | public | Gives access to promotion management (A4). |
| viewSalesReports() | user_id | Report options | public | Gives access to sales reports (A5). |

#### 4.2.1.5 Class M_UserSession

**Description:** Stores the login sessions of registered users so that a session can be validated, expired after inactivity and invalidated at logout.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| session_id | string | private | Unique identifier (token reference) of the session. |
| user_id | string | private | Account that owns the session. |
| created_at | datetime | private | Date and time when the session was created at login. |
| expiry_time | datetime | private | Time after which the inactive session is no longer valid. |
| status | string | private | Session status: ACTIVE, EXPIRED or INVALIDATED. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| createSession() | user_id | session_id | public | Creates a new active session after a successful login (U2). |
| validateSession() | session_id | boolean | public | Checks that the session exists, is active and has not expired. |
| invalidateSession() | user_id | Success/Failure | public | Invalidates the user's active session at logout (U3). |

#### 4.2.1.6 Class M_Category

**Description:** Stores the clothing categories used to organize the catalog and to filter products.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| category_id | string | private | Unique identifier of the category. |
| name | string | private | Category name shown in the catalog. |
| description | string | private | Short description of the category. |
| status | string | private | Whether the category is shown in the catalog: ACTIVE or INACTIVE. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getCategories() | None | Category list | public | Retrieves the active categories for the catalog and the product form. |
| saveCategory() | category_data | Success/Failure | public | Creates or updates a category. |

#### 4.2.1.7 Class M_Product

**Description:** Stores the catalog information of a clothing product that is shared by all of its size and color variants.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| product_id | string | private | Unique identifier of the product. |
| category_id | string | private | Category the product belongs to. |
| name | string | private | Product name. |
| description | string | private | Product description, such as material, fit and care. |
| base_price | decimal | private | Base selling price in VND. |
| images | list | private | Locations of the product images. |
| status | string | private | ACTIVE products are shown in the catalog; INACTIVE products are hidden. |
| created_at | datetime | private | Date and time when the product was created. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| retrieveProducts() | None | Product list | public | Returns the active products for the catalog page (U5). |
| findMatchingProducts() | keywords, filters | Product list | public | Returns active products matching the keywords and the category, size, color and price filters (U5). |
| retrieveProductDetails() | product_id | Product details | public | Returns the description, variants, price and stock of one product (U5, U11). |
| getAvailableProducts() | None | Product list | public | Returns the products that can be recommended (U11). |
| findAllProducts() | None | Product list | public | Returns all products, including inactive ones, for product management (A1). |
| findProduct() | product_id | Product details | public | Returns one product for editing (A1). |
| saveProduct() | product_data | Success/Failure | public | Creates or updates a product and its variants (A1). |
| deactivateProduct() | product_id | Success/Failure | public | Sets the product status to INACTIVE so it no longer appears in the catalog (A1). |
| updateAvailability() | variant_id | Success/Failure | public | Refreshes the availability shown to customers after a stock change (A2). |

#### 4.2.1.8 Class M_ProductVariant

**Description:** Stores each purchasable size and color combination of a product.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| variant_id | string | private | Unique identifier of the variant. |
| product_id | string | private | Product the variant belongs to. |
| size | string | private | Size of the variant, such as S, M, L or XL. |
| color | string | private | Color of the variant. |
| price | decimal | private | Selling price of the variant in VND. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getVariants() | product_id | Variant list | public | Returns the sizes and colors of a product. |
| checkProductAvailability() | items | Availability result | public | Checks through M_Inventory that the selected variants and quantities are in stock (U6, U7). |
| validateQuantity() | item | Validation result | public | Checks a changed cart quantity against the available stock (U6). |

#### 4.2.1.9 Class M_Inventory

**Description:** Stores the stock of each product variant, including the quantity reserved by orders that are waiting for payment.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| inventory_id | string | private | Unique identifier of the inventory record. |
| variant_id | string | private | Variant whose stock is recorded. |
| quantity | integer | private | Quantity available for sale. |
| reserved_quantity | integer | private | Quantity reserved by pending orders. |
| updated_at | datetime | private | Date and time of the last stock change. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| findStock() | variant_id | quantity | public | Returns the current stock of a variant (A2). |
| saveStock() | variant_id, quantity | Success/Failure | public | Records a stock adjustment entered by staff or an administrator (A2). |
| reserveStock() | variant_id, quantity | Success/Failure | public | Reserves stock within the order-creation transaction to prevent overselling (U7). |

#### 4.2.1.10 Class M_ShoppingCart

**Description:** Stores the shopping cart of a customer.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| cart_id | string | private | Unique identifier of the cart. |
| user_id | string | private | Customer who owns the cart. |
| subtotal | decimal | private | Current total of the items in the cart. |
| updated_at | datetime | private | Date and time of the last change to the cart. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getCart() | customer_id | Cart items | public | Returns the items in the customer's cart (U7). |
| saveCartItem() | item | Success/Failure | public | Adds a selected variant to the cart (U6). |
| saveCartChanges() | item | Success/Failure | public | Saves a changed quantity or removes an item (U6). |
| calculateCartTotal() | customer_id | decimal | public | Recalculates the cart subtotal (U6). |
| removePurchasedItems() | user_id, items | Success/Failure | public | Removes only the paid quantities from the cart after a verified payment (U7). |

#### 4.2.1.11 Class M_CartItem

**Description:** Stores one selected variant and its quantity in a shopping cart.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| cart_item_id | string | private | Unique identifier of the cart item. |
| cart_id | string | private | Cart that contains the item. |
| variant_id | string | private | Selected product variant. |
| quantity | integer | private | Selected quantity. |
| unit_price | decimal | private | Unit price of the variant when it was added. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| updateItemQuantity() | quantity | Success/Failure | public | Changes the quantity of this item. |
| getLineTotal() | None | decimal | public | Returns unit_price multiplied by quantity. |

#### 4.2.1.12 Class M_Order

**Description:** Stores an order placed by a customer, its delivery details, totals and fulfillment status. The status follows PENDING, CONFIRMED, SHIPPING, DELIVERED, or CANCELLED.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| order_id | string | private | Unique identifier of the order. |
| user_id | string | private | Customer who placed the order. |
| promotion_id | string | private | Promotion applied to the order, if any. |
| recipient_name | string | private | Name of the person receiving the order. |
| shipping_address | string | private | Delivery address entered at checkout. |
| contact_phone | string | private | Contact phone number for delivery. |
| discount_amount | decimal | private | Discount deducted by the applied promotion. |
| total_amount | decimal | private | Final amount payable. |
| order_status | string | private | PENDING, CONFIRMED, SHIPPING, DELIVERED or CANCELLED. |
| created_at | datetime | private | Date and time when the order was created. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| createPendingOrder() | details | order_id, amount | public | Creates a PENDING order and reserves its stock through M_Inventory in the same transaction (U7). |
| confirmOrder() | order_id | Success/Failure | public | Sets the order to CONFIRMED after a successful payment (U7). |
| retrieveOrders() | customer_id | Order list | public | Returns the orders of one customer with their statuses (U8). |
| getOrderStatus() | order_id, customer_id | Order details and status | public | Returns an order only if it belongs to the customer (U8). |
| findOrders() | None | Order list | public | Returns all orders with payment and fulfillment statuses (A3). |
| findOrder() | order_id | Order details | public | Returns the items, totals and payment of one order (A3). |
| saveStatus() | order_id, status | Success/Failure | public | Saves a validated new order status (A3). |
| checkCompletedPurchase() | customer_id, product_id | boolean | public | Checks that the customer has a DELIVERED order containing the product (U9). |
| getOrders() | period | Order list | public | Returns the orders of a reporting period (A5). |

#### 4.2.1.13 Class M_OrderItem

**Description:** Stores one purchased variant of an order with the price captured at checkout.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| order_item_id | string | private | Unique identifier of the order item. |
| order_id | string | private | Order that contains the item. |
| variant_id | string | private | Purchased variant. |
| quantity | integer | private | Purchased quantity. |
| unit_price | decimal | private | Unit price at the time of purchase. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| calculateSubtotal() | None | decimal | public | Returns unit_price multiplied by quantity. |

#### 4.2.1.14 Class M_Payment

**Description:** Stores the payment of an order processed by the external payment system (VNPay or MoMo).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| payment_id | string | private | Unique identifier of the payment. |
| order_id | string | private | Order being paid. |
| gateway | string | private | Payment gateway used: VNPAY or MOMO. |
| amount | decimal | private | Amount sent for payment. |
| payment_status | string | private | PENDING, SUCCESS or FAILED. |
| transaction_ref | string | private | Transaction reference returned by the gateway. |
| paid_at | datetime | private | Date and time when the payment succeeded. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| savePayment() | order_id, result | Success/Failure | public | Records the payment result returned by the gateway (U7). |
| getPayments() | period | Payment list | public | Returns the payments of a reporting period (A5). |

#### 4.2.1.15 Class M_Shipment

**Description:** Stores the delivery information of an order used for order tracking.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| shipment_id | string | private | Unique identifier of the shipment. |
| order_id | string | private | Order being delivered. |
| carrier | string | private | Delivery carrier. |
| tracking_number | string | private | Tracking number issued by the carrier. |
| delivery_status | string | private | Latest delivery status reported for the shipment. |
| estimated_delivery | datetime | private | Estimated delivery date. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| createShipment() | order_id, carrier | shipment_id | public | Creates the shipment when the order is handed to the carrier. |
| updateTrackingInfo() | shipment_id, tracking_data | Success/Failure | public | Updates the tracking number and delivery status. |
| getTrackingDetails() | order_id | Tracking details | public | Returns the carrier, tracking number and delivery status of an order (U8). |

#### 4.2.1.16 Class M_Promotion

**Description:** Stores a discount or promotional campaign with its validity period, eligibility condition and applicable products.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| promotion_id | string | private | Unique identifier of the promotion. |
| name | string | private | Name of the promotional campaign. |
| code | string | private | Code entered by the customer at checkout. |
| discount_type | string | private | PERCENTAGE or FIXED_AMOUNT. |
| discount_value | decimal | private | Percentage or amount deducted. |
| min_order_value | decimal | private | Minimum order value required (eligibility). |
| applicable_products | list | private | Products to which the promotion applies; empty means all products. |
| start_date | datetime | private | Start of the validity period. |
| end_date | datetime | private | End of the validity period. |
| is_active | boolean | private | Whether the promotion can currently be applied. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| findAllPromotions() | None | Promotion list | public | Returns the existing promotions (A4). |
| findPromotion() | promotion_id | Promotion details | public | Returns one promotion for editing (A4). |
| savePromotion() | promotion_data | Success/Failure | public | Creates or updates a promotion (A4). |
| validatePromotion() | code, order_data | boolean | public | Checks the validity period, active status, eligibility and applicable products for an order (U7). |
| applyDiscount() | promotion_id, order_total | decimal | public | Calculates the discount for an eligible order (U7). |

#### 4.2.1.17 Class M_Review

**Description:** Stores the rating and written feedback of a customer for a purchased product, subject to moderation.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| review_id | string | private | Unique identifier of the review. |
| product_id | string | private | Reviewed product. |
| user_id | string | private | Customer who wrote the review. |
| rating | integer | private | Rating from 1 to 5 stars. |
| comment | string | private | Optional written feedback. |
| status | string | private | Moderation status: PENDING, APPROVED or REJECTED. |
| created_at | datetime | private | Date and time when the review was submitted. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| saveReview() | review | Success/Failure | public | Saves the review with PENDING moderation status (U9). |
| getProductReviews() | product_id | Review list | public | Returns the approved reviews of a product. |

#### 4.2.1.18 Class M_CustomerActivity

**Description:** Records browsing and purchasing activity of guests and customers, used to generate personalized recommendations.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| activity_id | string | private | Unique identifier of the activity record. |
| user_id | string | private | Customer who performed the activity; empty for a guest. |
| visitor_id | string | private | Anonymous identifier of a guest's browser. |
| product_id | string | private | Product involved in the activity. |
| activity_type | string | private | VIEW, ADD_TO_CART or PURCHASE. |
| created_at | datetime | private | Date and time of the activity. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| recordActivity() | activity_data | Success/Failure | public | Records a product view, add-to-cart or purchase. |
| getCustomerActivityAndPurchaseHistory() | user_id or visitor_id | Customer data | public | Returns the activity and, for customers, the purchase history used to rank products (U11). |

### 4.2.2 View Package

The View package contains the pages, forms and display components used by guests, customers, staff and administrators, as shown in Figure 4.3. Each view corresponds to a screen in Section 4.4 and sends user actions to the matching controller in Section 4.2.3.

#### 4.2.2.1 Class V_RegistrationForm

**Description:** Registration form used by a guest to create an account (U1).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| usernameField | string | private | Input field for the username. |
| emailField | string | private | Input field for the email address. |
| passwordField | string | private | Input field for the password. |
| confirmPasswordField | string | private | Input field for confirming the password. |
| submitButton | button | private | Button that submits the registration form. |
| errorMessages | list | private | Validation errors returned for the form. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayForm() | None | None | public | Renders the registration form. |
| validateInput() | form_data | boolean | public | Checks required fields and formats before submission. |
| showErrorMessage() | message | None | public | Displays validation or duplicate-email errors. |

#### 4.2.2.2 Class V_LoginForm

**Description:** Login form for customers, staff and administrators (U2).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| emailField | string | private | Input field for the username or email. |
| passwordField | string | private | Input field for the password. |
| submitButton | button | private | Button that submits the credentials. |
| errorMessages | list | private | Error messages for invalid credentials or inactive accounts. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayForm() | None | None | public | Renders the login form. |
| validateInput() | form_data | boolean | public | Checks that both fields are filled in. |
| showErrorMessage() | message | None | public | Displays the login error so the user can try again. |

#### 4.2.2.3 Class V_LogoutConfirmationDialog

**Description:** Dialog that asks a logged-in user to confirm logout (U3).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| dialogText | string | private | Confirmation message. |
| confirmButton | button | private | Button that confirms logout. |
| cancelButton | button | private | Button that closes the dialog. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayDialog() | None | None | public | Shows the confirmation dialog. |
| confirmLogout() | None | None | public | Sends the logout request and redirects to the login page. |
| cancelLogout() | None | None | public | Closes the dialog without ending the session. |

#### 4.2.2.4 Class V_ProfileForm

**Description:** Profile form for viewing and updating personal information (U4).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| nameField | string | private | Input field for the full name. |
| phoneField | string | private | Input field for the phone number. |
| addressField | string | private | Input field for the shipping address. |
| avatarUpload | file | private | Control for uploading an avatar image. |
| saveButton | button | private | Button that submits the changes. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayProfile() | user_profile | None | public | Displays the current profile information. |
| editProfile() | form_data | None | public | Submits the changed fields for validation and saving. |
| showUpdateStatus() | message | None | public | Displays the success message or validation errors. |

#### 4.2.2.5 Class V_ProductCatalogView

**Description:** Catalog page for browsing and searching products (U5).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| productList | list | private | Products matching the current search and filters. |
| categoryMenu | list | private | Available categories. |
| searchBar | string | private | Input field for search keywords. |
| filterPanel | object | private | Size, color and price-range filters. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayProducts() | product_list | None | public | Shows products with images, prices and availability. |
| applyFilters() | filters | None | public | Sends the selected filters and refreshes the list. |
| enterSearchQuery() | keywords | None | public | Sends the search keywords. |

#### 4.2.2.6 Class V_ProductDetailView

**Description:** Product detail page showing the description, variants, stock and reviews of one product (U5, U6).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| productInfo | object | private | Description, price and images of the product. |
| sizeSelector | list | private | Available sizes. |
| colorSelector | list | private | Available colors. |
| quantityInput | integer | private | Selected quantity. |
| addToCartButton | button | private | Button that adds the selected variant to the cart. |
| reviewSection | list | private | Approved reviews of the product. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayProductDetails() | product_details | None | public | Displays the product information and stock. |
| selectVariant() | size, color | None | public | Updates price and availability for the selected variant. |

#### 4.2.2.7 Class V_RecommendationSection

**Description:** Section of the homepage that shows personalized recommendations (U11).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| recommendedProductList | list | private | Recommended products. |
| sectionTitle | string | private | Title of the section. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayRecommendations() | product_list | None | public | Displays the recommended products. |
| selectRecommendedItem() | product_id | None | public | Opens the detail page of a recommended product. |

#### 4.2.2.8 Class V_ShoppingCartView

**Description:** Shopping cart page (U6).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| cartItemsList | list | private | Items in the cart. |
| quantityControls | list | private | Controls for changing item quantities. |
| removeButtons | list | private | Buttons for removing items. |
| subtotalLabel | decimal | private | Current cart subtotal. |
| checkoutButton | button | private | Button that starts checkout. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayCart() | cart | None | public | Shows the cart items and subtotal. |
| updateItemQuantity() | cart_item_id, quantity | None | public | Sends a quantity change or removal. |
| proceedToCheckout() | None | None | public | Opens the checkout page. |
| showStockError() | message | None | public | Displays an availability error. |

#### 4.2.2.9 Class V_CheckoutForm

**Description:** Checkout page for entering delivery details, choosing the payment method and seeing the payment result (U7).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| recipientField | string | private | Input field for the recipient name. |
| shippingAddressField | string | private | Input field for the delivery address. |
| contactField | string | private | Input field for the contact phone number. |
| paymentMethodSelector | string | private | Choice of VNPay or MoMo. |
| promoCodeField | string | private | Optional promotion code. |
| policyLinks | list | private | Links to the Terms of Service, Privacy Policy and Return and Refund policies. |
| placeOrderButton | button | private | Button that submits the order. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayCheckoutForm() | cart, user_profile | None | public | Shows the order summary and pre-filled delivery details. |
| submitOrder() | order_data | None | public | Submits the order and redirects to the payment gateway. |
| displayPaymentResult() | payment_status | None | public | Shows the order confirmation or the payment failure message. |

#### 4.2.2.10 Class V_OrderTrackingView

**Description:** Order history and tracking page (U8).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| orderHistoryList | list | private | Orders of the customer and their statuses. |
| selectedOrderDetails | object | private | Items and totals of the selected order. |
| shipmentStatusBar | string | private | Status timeline of the selected order. |
| trackingNumberLabel | string | private | Carrier and tracking number. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayOrders() | order_list | None | public | Shows the customer's orders. |
| displayTrackingInfo() | tracking_details | None | public | Shows the status and delivery details of the selected order. |
| displayErrorMessage() | message | None | public | Displays an error when tracking information cannot be retrieved. |

#### 4.2.2.11 Class V_ProductReviewForm

**Description:** Review form for a purchased product (U9).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| ratingSelector | integer | private | Star rating from 1 to 5. |
| commentField | string | private | Optional written feedback. |
| submitReviewButton | button | private | Button that submits the review. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayReviewForm() | product_id | None | public | Shows the rating and comment fields. |
| submitReview() | review_data | None | public | Sends the review for validation and saving. |
| showEligibilityError() | message | None | public | Displays a message when the customer is not eligible to review. |

#### 4.2.2.12 Class V_ProductManagementForm

**Description:** Product management page for staff and administrators (A1).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| productList | list | private | Existing products. |
| productFormFields | object | private | Name, description, price, images, sizes, colors and category. |
| saveButton | button | private | Button that saves the product. |
| statusToggle | boolean | private | Control for activating or deactivating the product. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayProductList() | product_list | None | public | Shows the products and available actions. |
| displayProductForm() | product | None | public | Shows the add or edit form. |
| refreshProductList() | None | None | public | Reloads the list after a save. |
| displayErrors() | errors | None | public | Shows validation errors. |

#### 4.2.2.13 Class V_InventoryManagementView

**Description:** Inventory management page for staff and administrators (A2).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| variantSelector | string | private | Selected product variant. |
| currentStockLabel | integer | private | Current stock of the variant. |
| stockAdjustmentInput | integer | private | Adjustment or new quantity. |
| updateButton | button | private | Button that submits the update. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayCurrentStock() | quantity | None | public | Shows the stock of the selected variant. |
| submitStockUpdate() | variant_id, quantity | None | public | Sends the stock update. |
| showConfirmation() | message | None | public | Shows the update confirmation. |
| displayErrors() | errors | None | public | Shows an invalid-quantity error. |

#### 4.2.2.14 Class V_OrderManagementView

**Description:** Order processing page for staff and administrators (A3).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| orderList | list | private | Orders with payment and fulfillment statuses. |
| orderDetailPanel | object | private | Details of the selected order. |
| statusDropdown | string | private | Valid next statuses. |
| updateStatusButton | button | private | Button that saves the new status. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayOrderList() | order_list | None | public | Shows the orders. |
| displayOrderDetails() | order | None | public | Shows the selected order. |
| updateOrderStatus() | order_id, status | None | public | Sends the status update. |
| displayErrors() | errors | None | public | Shows an invalid-transition error. |

#### 4.2.2.15 Class V_PromotionManagementForm

**Description:** Promotion management page for administrators (A4).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| promotionList | list | private | Existing promotions and their status. |
| discountField | decimal | private | Discount type and value. |
| validityDatePicker | object | private | Start and end dates. |
| eligibilityFields | object | private | Minimum order value and applicable products. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayPromotions() | promotion_list | None | public | Shows the promotions and available actions. |
| displayPromotionForm() | promotion | None | public | Shows the create or edit form. |
| showSaveSuccess() | message | None | public | Shows the save confirmation. |
| displayErrors() | errors | None | public | Shows invalid settings or date-range errors. |

#### 4.2.2.16 Class V_SalesReportView

**Description:** Sales report page for administrators (A5).

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| reportTypeSelector | string | private | Selected report type. |
| dateRangeFilter | object | private | Reporting period. |
| salesMetricsPanel | object | private | Sales totals and other metrics. |
| chartContainer | object | private | Charts of the report data. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| displayReportOptions() | None | None | public | Shows the report types and date filters. |
| renderSalesReport() | report_data | None | public | Displays the calculated metrics and charts. |
| adjustFilters() | filters | None | public | Sends changed filters to regenerate the report. |

### 4.2.3 Controller Package

The Controller package receives requests from the View, validates input, applies the business rules of each use case, calls the Model classes and external services, and returns the result for display. Each controller realizes the use cases listed in its description.

#### 4.2.3.1 Class C_RegistrationController

Description: Handles account registration (U1): validates the submitted details, checks that the email is not already registered, and creates the account through M_User.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| user_data | object | private | Registration details submitted by the user (username, email, password). |
| validation_rules | object | private | Rules applied to the submitted details, such as required fields, email format and password strength. |
| registration_status | string | private | Outcome of the latest registration attempt (success or error). |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| validateInput() | user_data | Valid/Invalid with error list | private | Checks the submitted details against validation_rules before an account is created. |
| checkEmailAvailability() | email | boolean | public | Checks through M_User.findByEmail() whether the email is already registered. |
| register() | user_data | Success/Failure | public | Validates the details, checks the email, creates the account and returns the result so the View can show a success message and redirect to the login page, or show the validation error. |

#### 4.2.3.2 Class C_AuthenticationController

Description: Handles login (U2): verifies the submitted credentials, creates a session for an active account and determines which dashboard the user's role sees.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| login_data | object | private | Username or email and password entered by the user. |
| auth_status | string | private | Result of the latest login attempt (authenticated or failed). |
| error_message | string | private | Message returned to the View when the credentials are invalid or the account is inactive. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| authenticate() | credentials | Success (with role)/Failure | public | Finds the account through M_User, verifies the password and the account status, and on success creates a session through M_UserSession. |
| verifyPassword() | password, password_hash | boolean | private | Compares the entered password with the stored one-way hash. |
| handleFailedLogin() | login_data | error_message | private | Produces the error returned to the View when the credentials are invalid or the account is inactive, so the user can try again. |
| redirectToRoleDashboard() | role | string | public | Selects the dashboard shown for the Customer, Staff or Admin role after a successful login. |

#### 4.2.3.3 Class C_SessionController

Description: Handles logout (U3) and session checks: ends the user's session and removes the authentication data held on the client.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| session_id | string | private | Identifier of the session being checked or ended. |
| user_id | string | private | Unique identifier of the account that owns the session. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| logout() | session_id | Success/Failure | public | Ends the session after the user confirms logout, clears the authentication data and returns a redirect to the login page. |
| validateSession() | session_id | boolean | public | Checks that the session exists, is active and has not expired through inactivity. |
| invalidateSession() | session_id | Success/Failure | public | Marks the session as invalid through M_UserSession so it cannot be used again. |
| clearAuthenticationData() | none | Success/Failure | private | Removes the tokens and cookies that identify the user's session. |

#### 4.2.3.4 Class C_ProfileController

Description: Handles viewing and updating a user's profile (U4): loads the saved information, validates the changes and saves them through M_User.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| user_profile | object | private | Full name, phone number, shipping address and avatar of the user. |
| update_status | string | private | Outcome of the latest profile update (saved or rejected). |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getProfile() | user_id | user_profile | public | Retrieves the user's current profile information through M_User for display in the profile form. |
| validateProfile() | user_profile | Valid/Invalid with error list | private | Checks the submitted name, phone number, shipping address and avatar before saving. |
| updateProfile() | user_id, user_profile | Success/Failure | public | Validates the changes and saves them through M_User, returning a success message or the validation errors. |

#### 4.2.3.5 Class C_ProductController

Description: Handles browsing and searching the catalog (U5) and product management by staff and administrators (A1). Saving and deactivating products require the Staff or Admin role.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| product_data | object | private | Product information such as name, description, price, images, sizes, colors and category. |
| search_query | string | private | Keywords entered by the user when searching the catalog. |
| filter_criteria | object | private | Selected filters: category, size, color and price range. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getProducts() | none | Product list | public | Retrieves the available products and categories for the catalog page. |
| searchProducts() | search_query, filter_criteria | Product list | public | Searches M_Product using the keywords and filters and returns matching products with images, prices and availability. |
| getProductDetails() | product_id | Product details | public | Retrieves the description, sizes, colors, price and stock information of one product. |
| getProductList() | none | Product list | public | Retrieves all products, including inactive ones, for the product management page (A1). |
| getProduct() | product_id | Product details | public | Retrieves one product for editing in the product form (A1). |
| validate() | product_data | Valid/Invalid with error list | private | Checks the submitted product information before it is saved. |
| saveProduct() | product_data | Success/Failure | public | Validates the data and creates or updates the product through M_Product, then returns the refreshed product list. |
| deactivateProduct() | product_id | Success/Failure | public | Marks the product as inactive through M_Product so it no longer appears in the catalog. |

#### 4.2.3.6 Class C_CartController

Description: Handles the customer's shopping cart (U6): adds items after an availability check, updates quantities and recalculates the total.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| cart_data | object | private | Contents of the customer's cart. |
| item_data | object | private | Selected product, size, color and quantity of the item being added or changed. |
| subtotal | decimal | private | Current cart total calculated from unit prices and quantities. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| addToCart() | item_data | Cart/Failure | public | Checks availability, adds the item through M_ShoppingCart and returns the updated cart, or an unavailable-stock error. |
| checkProductAvailability() | item_data | boolean | private | Confirms that the selected variant and quantity are in stock. |
| updateCart() | item_data | Cart/Failure | public | Validates the changed quantity, then updates or removes the item and returns the refreshed cart. |
| calculateCartTotal() | user_id | decimal | public | Recalculates the cart subtotal through M_ShoppingCart after any change. |

#### 4.2.3.7 Class C_OrderController

Description: Handles placing and paying for an order (U7), tracking orders (U8) and order processing by staff and administrators (A3). It communicates with the external payment gateway and, where enabled, the external notification service.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| order_data | object | private | Delivery details, payment method, promotion code and items of the order. |
| order_status | string | private | Current processing and delivery state of the order. |
| payment_status | string | private | Result returned for the order's payment (pending, successful or failed). |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| validateCart() | user_id | Success/Failure | public | Retrieves the cart and checks stock before checkout; rejects checkout if the cart is invalid or an item is out of stock. |
| placeOrder() | order_data | order_id | public | Creates a pending order through M_Order, applying a valid promotion when supplied, and reserves the ordered stock. |
| processPayment() | order_id | payment_url | public | Records a pending payment and returns the gateway payment URL. The order is confirmed only when the signed IPN callback is verified; if payment fails the order stays pending and the customer can retry. |
| getCustomerOrders() | user_id | Order list | public | Retrieves the customer's orders and their current statuses. |
| trackOrder() | order_id, user_id | Order status and tracking details | public | Checks that the order belongs to the customer, then returns its status and shipment details; otherwise returns a tracking error. |
| getOrderList() | none | Order list | public | Retrieves all orders with payment and fulfillment statuses for staff and administrators. |
| getOrder() | order_id | Order details | public | Retrieves the items, totals, payment and status of one order. |
| updateStatus() | order_id, new_status | Success/Failure | public | Validates the status transition, saves it through M_Order and, where notification is enabled, asks the external notification service to inform the customer. |
| validateTransition() | order_id, new_status | boolean | private | Checks that the new status is a valid next step: PENDING → CONFIRMED → SHIPPING → DELIVERED, or CANCELLED. |

#### 4.2.3.8 Class C_ReviewController

Description: Handles product reviews (U9): checks that the customer may review the product, validates the review and saves it through M_Review.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| review_data | object | private | Product, star rating and written comment submitted by the customer. |
| eligibility_status | string | private | Whether the customer is allowed to review the product. |
| average_rating | decimal | private | Average star rating of the product's saved reviews. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| checkReviewEligibility() | user_id, product_id | boolean | public | Checks through M_Order that the customer has a completed purchase of the product. |
| validateReview() | review_data | Valid/Invalid with error list | private | Checks the rating and comment against the review rules. |
| submitReview() | review_data | Success/Failure | public | Validates the review and saves it through M_Review, subject to moderation, and returns a confirmation. |

#### 4.2.3.9 Class C_RecommendationController

Description: Handles personalized recommendations (U11): gathers the customer's activity and purchase history, ranks the available products and returns the list to the View.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| customer_history | list | private | Customer activity and purchase history used to rank products. |
| product_catalog | list | private | Available products considered for recommendation. |
| ranked_list | list | private | Products ordered by relevance to the customer. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getCustomerActivity() | user_id | customer_history | public | Retrieves the customer's activity and purchase history through M_CustomerActivity. |
| rankRecommendedProducts() | customer_history, product_catalog | ranked_list | private | Ranks the available products according to the customer's history. |
| requestRecommendations() | user_id | Product list | public | Collects the history and the product catalog, ranks the products and returns the recommended list for the homepage. |
| getProductDetails() | product_id | Product details | public | Retrieves the details of the selected recommended product through M_Product. |

#### 4.2.3.10 Class C_InventoryController

Description: Handles inventory management by staff and administrators (A2): shows current stock, validates adjustments and updates the availability shown to customers.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| variant_id | string | private | Identifier of the product variant whose stock is managed. |
| stock_quantity | integer | private | Stock quantity entered or retrieved for the variant. |
| validation_status | string | private | Result of validating the entered quantity. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getStock() | variant_id | stock_quantity | public | Retrieves the current stock of the variant through M_Inventory. |
| validate() | stock_quantity | Valid/Invalid with error list | private | Checks that the entered adjustment or quantity is acceptable. |
| updateStock() | variant_id, stock_quantity | Success/Failure | public | Validates the quantity and records the inventory change through M_Inventory. |
| updateAvailability() | variant_id | Success/Failure | public | Updates the availability shown to customers after a stock change. |

#### 4.2.3.11 Class C_PromotionController

Description: Handles promotion management by administrators (A4): lists promotions, validates their settings and saves them with the correct active status.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| promotion_data | object | private | Discount value, validity period, eligibility and applicable products of the promotion. |
| validity_period | object | private | Start and end dates during which the promotion applies. |
| active_status | boolean | private | Whether the promotion is currently active. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getPromotionList() | none | Promotion list | public | Retrieves the existing promotions for the management page. |
| getPromotion() | promotion_id | Promotion details | public | Retrieves one promotion for editing (A4). |
| validate() | promotion_data | Valid/Invalid with error list | private | Checks the discount settings and that the date range is valid. |
| savePromotion() | promotion_data | Success/Failure | public | Validates the settings and creates or updates the promotion through M_Promotion. |
| setActiveStatus() | promotion_id | boolean | public | Sets the promotion's active status according to its validity period. |

#### 4.2.3.12 Class C_ReportController

Description: Handles sales reports for administrators (A5): retrieves order and payment data for the chosen period and calculates the sales metrics.

Attributes:

| **Attribute** | **Datatype** | **Accessibility** | **Description** |
|---|---|---|---|
| report_filters | object | private | Selected report type and reporting period. |
| order_data | list | private | Orders retrieved for the reporting period. |
| payment_data | list | private | Payments retrieved for the reporting period. |
| metrics | object | private | Calculated sales totals and other report figures. |

Methods:

| **Method** | **Input** | **Output** | **Accessibility** | **Description** |
|---|---|---|---|---|
| getReport() | report_filters | Sales report | public | Retrieves the orders and payments for the period, calculates the metrics and returns the report for display. |
| getOrders() | period | Order list | public | Retrieves the orders of the period through M_Order. |
| getPayments() | period | Payment list | public | Retrieves the payments of the period through M_Payment. |
| calculateMetrics() | order_data, payment_data | metrics | private | Calculates sales totals and other available metrics from the retrieved data. |

## 4.3 Data Storage Design

### 4.3.1 Overview

The database of the Online Clothing Shop Management System is derived from the Model package in Section 4.2.1. The user table stores customer, staff and administrator accounts, distinguished by role, and user_session supports session expiry and logout. The category, product, product_variant and inventory tables describe the catalog and the stock of each size and color combination. Shopping and purchasing data are stored in shopping_cart, cart_item, orders, order_item, payment and shipment. The promotion and promotion_product tables store discounts and the products they apply to. The review and customer_activity tables support product reviews and personalized recommendations.

| **Index** | **Table Name** | **Description** |
|---|---|---|
| 1 | user | Stores customer, staff and administrator accounts, login credentials, profile information, role and status. |
| 2 | user_session | Stores login sessions so they can expire after inactivity and be invalidated at logout. |
| 3 | category | Stores the clothing categories used to organize and filter the catalog. |
| 4 | product | Stores product information shared by all variants, such as name, description, category, price and images. |
| 5 | product_variant | Stores each purchasable size and color combination of a product. |
| 6 | inventory | Stores the available and reserved stock of each variant. |
| 7 | shopping_cart | Stores the shopping cart of each customer. |
| 8 | cart_item | Stores the variants and quantities selected in a cart. |
| 9 | orders | Stores customer orders, delivery details, totals and fulfillment status. |
| 10 | order_item | Stores each purchased variant with the price captured at checkout. |
| 11 | payment | Stores payments processed by the external payment system. |
| 12 | shipment | Stores carrier and tracking information used for order tracking. |
| 13 | promotion | Stores discounts and promotional campaigns with their validity period and eligibility. |
| 14 | promotion_product | Maps a promotion to the products it applies to. |
| 15 | review | Stores customer ratings and comments for purchased products, with moderation status. |
| 16 | customer_activity | Records guest and customer activity used to generate personalized recommendations. |

### 4.3.2 Detailed Data Storage Design

The following tables describe the fields of each table. Identifiers are generated primary keys and foreign keys enforce the relationships between tables. Monetary values use DECIMAL and are stored in Vietnamese Dong (VND). Passwords are stored only as one-way hashes. Status fields use the values defined in the Model package; order_status follows PENDING, CONFIRMED, SHIPPING, DELIVERED or CANCELLED.

**User Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | user_id | BIGINT | No | Primary Key | Unique identifier of the account. |
| 2 | username | VARCHAR(50) | No | Unique | Username used for login. |
| 3 | email | VARCHAR(255) | No | Unique | Email address used for login and notifications. |
| 4 | password_hash | VARCHAR(255) | No | - | One-way hash of the password. |
| 5 | full_name | NVARCHAR(120) | Yes | - | Full name of the user. |
| 6 | phone_number | VARCHAR(20) | Yes | - | Contact phone number. |
| 7 | shipping_address | NVARCHAR(500) | Yes | - | Default shipping address. |
| 8 | avatar | VARCHAR(500) | Yes | - | Location of the avatar image. |
| 9 | role | VARCHAR(20) | No | CHECK | CUSTOMER, STAFF or ADMIN. |
| 10 | status | VARCHAR(20) | No | DEFAULT 'ACTIVE' | ACTIVE or INACTIVE. |
| 11 | created_at | DATETIME2 | No | DEFAULT | Date and time when the account was created. |

**User Session Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | session_id | VARCHAR(64) | No | Primary Key | Unique session identifier. |
| 2 | user_id | BIGINT | No | Foreign Key | References user.user_id. |
| 3 | created_at | DATETIME2 | No | DEFAULT | Date and time of login. |
| 4 | expiry_time | DATETIME2 | No | - | Time after which the session expires. |
| 5 | status | VARCHAR(20) | No | DEFAULT 'ACTIVE' | ACTIVE, EXPIRED or INVALIDATED. |

**Category Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | category_id | BIGINT | No | Primary Key | Unique identifier of the category. |
| 2 | name | NVARCHAR(100) | No | Unique | Category name. |
| 3 | description | NVARCHAR(500) | Yes | - | Short description. |
| 4 | status | VARCHAR(20) | No | DEFAULT 'ACTIVE' | ACTIVE or INACTIVE. |

**Product Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | product_id | BIGINT | No | Primary Key | Unique identifier of the product. |
| 2 | category_id | BIGINT | No | Foreign Key | References category.category_id. |
| 3 | name | NVARCHAR(200) | No | - | Product name. |
| 4 | description | NVARCHAR(MAX) | Yes | - | Product description. |
| 5 | base_price | DECIMAL(12,2) | No | CHECK > 0 | Base price in VND. |
| 6 | images | NVARCHAR(MAX) | Yes | - | List of image locations stored as JSON. |
| 7 | status | VARCHAR(20) | No | DEFAULT 'ACTIVE' | ACTIVE or INACTIVE. |
| 8 | created_at | DATETIME2 | No | DEFAULT | Date and time of creation. |

**Product Variant Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | variant_id | BIGINT | No | Primary Key | Unique identifier of the variant. |
| 2 | product_id | BIGINT | No | Foreign Key | References product.product_id. |
| 3 | size | VARCHAR(20) | No | Unique with product_id and color | Size of the variant. |
| 4 | color | NVARCHAR(50) | No | - | Color of the variant. |
| 5 | price | DECIMAL(12,2) | No | CHECK > 0 | Selling price in VND. |

**Inventory Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | inventory_id | BIGINT | No | Primary Key | Unique identifier of the inventory record. |
| 2 | variant_id | BIGINT | No | Foreign Key, Unique | References product_variant.variant_id. |
| 3 | quantity | INT | No | CHECK >= 0 | Quantity available for sale. |
| 4 | reserved_quantity | INT | No | DEFAULT 0 | Quantity reserved by pending orders. |
| 5 | updated_at | DATETIME2 | No | DEFAULT | Date and time of the last change. |

**Shopping Cart Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | cart_id | BIGINT | No | Primary Key | Unique identifier of the cart. |
| 2 | user_id | BIGINT | No | Foreign Key, Unique | References user.user_id. |
| 3 | subtotal | DECIMAL(12,2) | No | DEFAULT 0 | Current subtotal of the cart. |
| 4 | updated_at | DATETIME2 | No | DEFAULT | Date and time of the last change. |

**Cart Item Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | cart_item_id | BIGINT | No | Primary Key | Unique identifier of the cart item. |
| 2 | cart_id | BIGINT | No | Foreign Key | References shopping_cart.cart_id. |
| 3 | variant_id | BIGINT | No | Foreign Key | References product_variant.variant_id. |
| 4 | quantity | INT | No | CHECK > 0 | Selected quantity. |
| 5 | unit_price | DECIMAL(12,2) | No | CHECK >= 0 | Unit price when added. |

**Orders Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | order_id | BIGINT | No | Primary Key | Unique identifier of the order. |
| 2 | user_id | BIGINT | No | Foreign Key | References user.user_id. |
| 3 | promotion_id | BIGINT | Yes | Foreign Key | References promotion.promotion_id when a promotion is applied. |
| 4 | recipient_name | NVARCHAR(120) | No | - | Name of the recipient. |
| 5 | shipping_address | NVARCHAR(500) | No | - | Delivery address. |
| 6 | contact_phone | VARCHAR(20) | No | - | Contact phone number. |
| 7 | discount_amount | DECIMAL(12,2) | No | DEFAULT 0 | Discount deducted. |
| 8 | total_amount | DECIMAL(12,2) | No | CHECK >= 0 | Final amount payable. |
| 9 | order_status | VARCHAR(20) | No | CHECK | PENDING, CONFIRMED, SHIPPING, DELIVERED or CANCELLED. |
| 10 | created_at | DATETIME2 | No | DEFAULT | Date and time of the order. |

**Order Item Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | order_item_id | BIGINT | No | Primary Key | Unique identifier of the order item. |
| 2 | order_id | BIGINT | No | Foreign Key | References orders.order_id. |
| 3 | variant_id | BIGINT | No | Foreign Key | References product_variant.variant_id. |
| 4 | quantity | INT | No | CHECK > 0 | Purchased quantity. |
| 5 | unit_price | DECIMAL(12,2) | No | CHECK >= 0 | Unit price at purchase. |

**Payment Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | payment_id | BIGINT | No | Primary Key | Unique identifier of the payment. |
| 2 | order_id | BIGINT | No | Foreign Key | References orders.order_id. |
| 3 | gateway | VARCHAR(20) | No | CHECK | VNPAY or MOMO. |
| 4 | amount | DECIMAL(12,2) | No | CHECK >= 0 | Amount sent for payment. |
| 5 | payment_status | VARCHAR(20) | No | CHECK | PENDING, SUCCESS or FAILED. |
| 6 | transaction_ref | VARCHAR(150) | Yes | Unique when present | Reference returned by the gateway. |
| 7 | paid_at | DATETIME2 | Yes | - | Date and time of successful payment. |

**Shipment Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | shipment_id | BIGINT | No | Primary Key | Unique identifier of the shipment. |
| 2 | order_id | BIGINT | No | Foreign Key, Unique | References orders.order_id. |
| 3 | carrier | NVARCHAR(100) | No | - | Delivery carrier. |
| 4 | tracking_number | VARCHAR(100) | Yes | - | Carrier tracking number. |
| 5 | delivery_status | NVARCHAR(100) | Yes | - | Latest delivery status. |
| 6 | estimated_delivery | DATETIME2 | Yes | - | Estimated delivery date. |

**Promotion Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | promotion_id | BIGINT | No | Primary Key | Unique identifier of the promotion. |
| 2 | name | NVARCHAR(150) | No | - | Campaign name. |
| 3 | code | VARCHAR(20) | No | Unique | Code entered at checkout. |
| 4 | discount_type | VARCHAR(20) | No | CHECK | PERCENTAGE or FIXED_AMOUNT. |
| 5 | discount_value | DECIMAL(12,2) | No | CHECK > 0 | Percentage or amount deducted. |
| 6 | min_order_value | DECIMAL(12,2) | No | DEFAULT 0 | Minimum order value required. |
| 7 | start_date | DATETIME2 | No | - | Start of the validity period. |
| 8 | end_date | DATETIME2 | No | CHECK > start_date | End of the validity period. |
| 9 | is_active | BIT | No | DEFAULT 1 | Whether the promotion can be applied. |

**Promotion Product Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | promotion_id | BIGINT | No | Primary Key, Foreign Key | References promotion.promotion_id. |
| 2 | product_id | BIGINT | No | Primary Key, Foreign Key | References product.product_id. |

**Review Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | review_id | BIGINT | No | Primary Key | Unique identifier of the review. |
| 2 | product_id | BIGINT | No | Foreign Key | References product.product_id. |
| 3 | user_id | BIGINT | No | Foreign Key | References user.user_id. |
| 4 | rating | TINYINT | No | CHECK 1-5 | Star rating. |
| 5 | comment | NVARCHAR(1000) | Yes | - | Written feedback. |
| 6 | status | VARCHAR(20) | No | DEFAULT 'PENDING' | PENDING, APPROVED or REJECTED. |
| 7 | created_at | DATETIME2 | No | DEFAULT | Date and time of submission. |

**Customer Activity Table**

| **Index** | **Field Name** | **Datatype** | **Nullable** | **Constraint** | **Description** |
|---|---|---|---|---|
| 1 | activity_id | BIGINT | No | Primary Key | Unique identifier of the activity. |
| 2 | user_id | BIGINT | Yes | Foreign Key | References user.user_id; empty for a guest. |
| 3 | visitor_id | VARCHAR(64) | Yes | - | Anonymous identifier of a guest's browser. |
| 4 | product_id | BIGINT | No | Foreign Key | References product.product_id. |
| 5 | activity_type | VARCHAR(20) | No | CHECK | VIEW, ADD_TO_CART or PURCHASE. |
| 6 | created_at | DATETIME2 | No | DEFAULT | Date and time of the activity. |

## 4.4 User Interface Design

### 4.4.1 Interface Screens

The user interface uses a responsive layout for desktop, tablet and mobile viewports. The figures below are screenshots of the implemented system (desktop, 1280 px wide) running with demonstration data, covering the 16 primary screens and modals. They follow the "Editorial" visual direction defined in `docs/ui-guidelines.md`: a cream background, serif display type, and a single rust accent shared by the storefront and the Operations Portal.

#### 4.4.1.1 Homepage (HomePage — U5, U11)

![](media/image38.png)

#### 4.4.1.2 Register Form (RegisterPage — U1)

![](media/image39.png)

#### 4.4.1.3 Login Form (LoginPage — U2)

![](media/image40.png)

#### 4.4.1.4 Log Out Confirmation (AccountPage Modal — U3)

![](media/image41.png)

#### 4.4.1.5 Update Information (ProfilePage — U4)

![](media/image42.png)

#### 4.4.1.6 Product Catalog & Search (ProductCatalogPage — U5)

![](media/image43.png)

#### 4.4.1.7 Product Detail (ProductPage — U5)

![](media/image44.png)

#### 4.4.1.8 Shopping Cart (ShoppingCartPage — U6)

![](media/image45.png)

#### 4.4.1.9 Checkout and Payment (CheckoutPage — U7)

![](media/image46.png)

#### 4.4.1.10 Order History & Tracking (OrderTrackingPage — U8)

![](media/image47.png)

#### 4.4.1.11 Product Review Form (ProductReviewPage — U9)

![](media/image48.png)

#### 4.4.1.12 Product Management (ProductManagementPage — A1)

![](media/image49.png)

#### 4.4.1.13 Inventory Management (InventoryManagementPage — A2)

![](media/image50.png)

#### 4.4.1.14 Order Processing Management (OrderManagementPage — A3)

![](media/image51.png)

#### 4.4.1.15 Promotion Management (PromotionManagementPage — A4)

![](media/image52.png)

#### 4.4.1.16 Sales Reports & Analytics (SalesReportPage — A5)

![](media/image53.png)

### 4.4.2 Interface Specification

Each screen is governed by strict field-level data types, mandatory rules, and client/server validation logic:

#### 4.4.2.1 Homepage (HomePage)

| **Interface** | Homepage |
|---|---|
| **Content** | Interface for all users showing categories, search, language selection and personalized product recommendations |
| **Condition** | User opens the online shop |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **searchInput** | Text Input | String | No | Max 100 chars; submitting navigates to ProductCatalogPage with ?q= |
| **categoryNavLinks** | Navigation Links | CategoryID | No | Filters catalog by selected category ID |
| **languageToggle** | Switch | Enum(VI, EN) | No | Switches the interface language on the translated screens (catalog, product page, product and inventory management) |
| **recommendedGrid** | Dynamic Card List | List<ProductDTO> | Yes | Loads up to 8 personalized items via RecommendationController within 2s |

#### 4.4.2.2 Register Form (RegisterPage)

| **Interface** | Register Form |
|---|---|
| **Content** | Interface for creating a new account |
| **Condition** | User selects Register on the Homepage or Login Form |
| **Complexity** | Simple |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **usernameInput** | Text Input | String | Yes | 3–50 characters (letters, digits, underscore); must be unique |
| **emailInput** | Email Input | String | Yes | Valid email format; checked for uniqueness against user.email |
| **passwordInput** | Password Input | String | Yes | Min 8 chars, at least 1 uppercase, 1 lowercase, and 1 digit |
| **confirmPasswordInput** | Password Input | String | Yes | Must match passwordInput exactly |
| **registerBtn** | Submit Button | Event | Yes | Calls POST /api/auth/register; redirects to LoginPage on success |

#### 4.4.2.3 Login Form (LoginPage)

| **Interface** | Login Form |
|---|---|
| **Content** | Interface for logging in to an active account |
| **Condition** | a. User selects Log In on the Homepage<br>b. Redirect after registering or after opening a page that requires login |
| **Complexity** | Simple |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **usernameOrEmailInput** | Text Input | String | Yes | Non-empty username or registered email address |
| **passwordInput** | Password Input | String | Yes | Non-empty string |
| **loginBtn** | Submit Button | Event | Yes | Calls POST /api/auth/login; redirects to role-appropriate home screen |

#### 4.4.2.4 Logout Confirmation (AccountPage Modal)

| **Interface** | Logout Confirmation |
|---|---|
| **Content** | Interface for confirming logout and ending the session |
| **Condition** | A logged-in user selects Log out from the account menu |
| **Complexity** | Simple |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **confirmLogoutBtn** | Primary Button | Event | Yes | Calls POST /api/auth/logout, clears cookies/tokens, redirects to LoginPage |
| **cancelLogoutBtn** | Secondary Button | Event | No | Closes confirmation modal without terminating session |

#### 4.4.2.5 Update Information (ProfilePage)

| **Interface** | Update Information |
|---|---|
| **Content** | Interface for viewing and updating the user's profile |
| **Condition** | A logged-in user selects Edit Profile from the account menu |
| **Complexity** | Simple |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **avatarUploader** | File Input | Image File | No | Accepts .jpg, .png, .webp (<= 2 MB) |
| **fullNameInput** | Text Input | String | Yes | 2–120 characters |
| **emailDisplay** | Read-Only Text | String | Yes | Immutable primary account identifier |
| **phoneNumberInput** | Tel Input | String | No | Valid Vietnamese/international phone format |
| **shippingAddressInput** | Textarea | String | No | Max 500 characters |
| **saveProfileBtn** | Submit Button | Event | Yes | Calls PUT /api/users/me; displays confirmation toast on success |

#### 4.4.2.6 Product Catalog (ProductCatalogPage)

| **Interface** | Product Catalog |
|---|---|
| **Content** | Interface for browsing, searching and filtering products |
| **Condition** | User opens the catalog, selects a category or submits a search |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **categoryFilter** | Checkbox Group | List<Int> | No | Filters products belonging to selected categories |
| **sizeFilter** | Pill Multi-Select | List<String> | No | Filters products having in-stock variants in selected sizes |
| **colorFilter** | Swatch Selector | List<String> | No | Filters by variant color |
| **minPrice / maxPrice** | Numeric Inputs | Decimal | No | Non-negative VND values; enforces minPrice <= maxPrice |
| **applyFilterBtn** | Action Button | Event | No | Queries GET /api/products and renders results within 2 seconds |

#### 4.4.2.7 Product Detail (ProductPage)

| **Interface** | Product Detail |
|---|---|
| **Content** | Interface for viewing product details, selecting a variant, adding it to the cart and reading reviews |
| **Condition** | User selects a product from the catalog, search results or recommendations |
| **Complexity** | Complex |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **colorSelector** | Radio Swatches | String | Yes | Updates displayed variant photo and available sizes |
| **sizeSelector** | Radio Buttons | String | Yes | Disables sizes where stockQuantity == 0 |
| **quantityStepper** | Number Stepper | Integer | Yes | Integer between 1 and variant.stockQuantity |
| **addToCartBtn** | Primary Button | Event | Yes | Calls POST /api/cart/items; prompts login if user is Guest |

#### 4.4.2.8 Shopping Cart (ShoppingCartPage)

| **Interface** | Shopping Cart |
|---|---|
| **Content** | Interface for viewing the cart and changing quantities or removing items |
| **Condition** | Customer adds a product to the cart or selects the cart icon |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **itemQtyInput** | Number Stepper | Integer | Yes | Must be 1 <= qty <= stockQuantity; updates subtotal immediately |
| **removeItemBtn** | Icon Button | Event | No | Deletes line item from cart and recalculates cart total |
| **checkoutBtn** | Primary Button | Event | Yes | Enabled only when cart is non-empty and all items are in stock |

#### 4.4.2.9 Checkout & Payment (CheckoutPage)

| **Interface** | Checkout & Payment |
|---|---|
| **Content** | Interface for entering delivery details, choosing the payment method and placing the order |
| **Condition** | Customer selects Checkout from a non-empty cart |
| **Complexity** | Complex |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **recipientNameInput** | Text Input | String | Yes | 2–120 characters; pre-filled from user profile |
| **recipientPhoneInput** | Tel Input | String | Yes | Required valid phone number for courier delivery |
| **shippingAddressInput** | Textarea | String | Yes | Non-empty full delivery address (max 500 chars) |
| **promoCodeInput** | Text Input | String | No | Optional; the server checks the validity period, minimum order value and applicable products when the order is placed |
| **paymentMethodRadio** | Radio Group | Enum | Yes | Must select VNPay or MoMo |
| **policyLinks** | Read-only Links | URL | Yes | Shows the Terms of Service, Privacy Policy and Return and Refund policies before the order is placed |
| **placeOrderBtn** | Submit Button | Event | Yes | Validates and reserves stock, creates a PENDING order and redirects to the external payment gateway |

#### 4.4.2.10 Order Tracking (OrderTrackingPage)

| **Interface** | Order Tracking |
|---|---|
| **Content** | Interface for viewing order history, order status and delivery details |
| **Condition** | Customer selects My Orders from the account menu |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **orderListTable** | Data List | List<OrderDTO> | Yes | Displays authenticated customer's orders sorted by createdAt DESC |
| **orderDetailDrawer** | Detail Panel | OrderDetailDTO | Yes | Shows shipment carrier, tracking code, and status timeline |
| **writeReviewBtn** | Action Button | Event | No | Visible only when orderStatus == 'DELIVERED' and item not yet reviewed |

#### 4.4.2.11 Product Review Form (ProductReviewPage)

| **Interface** | Product Review Form |
|---|---|
| **Content** | Interface for rating and commenting on a purchased product |
| **Condition** | Customer selects Write a Review for a delivered order |
| **Complexity** | Simple |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **ratingStars** | Star Selector | Integer | Yes | Required integer value from 1 to 5 |
| **commentTextarea** | Textarea | String | No | Optional written review up to 1,000 characters (sanitized against XSS) |
| **submitReviewBtn** | Submit Button | Event | Yes | Verifies purchase eligibility and saves the review with PENDING moderation status |

#### 4.4.2.12 Product Management (ProductManagementPage)

| **Interface** | Product Management |
|---|---|
| **Content** | Interface for creating, editing and deactivating products |
| **Condition** | Staff or Admin selects Product Management in the operations portal |
| **Complexity** | Complex |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **productNameInput** | Text Input | String | Yes | 3–200 characters |
| **categorySelect** | Dropdown | Integer | Yes | Valid category_id from the category table |
| **basePriceInput** | Currency Input | Decimal | Yes | Positive number in VND (> 0) |
| **variantMatrixInputs** | Dynamic Rows | List<VariantDTO> | Yes | At least 1 variant with unique (size, color) pair and stock >= 0 |
| **saveProductBtn** | Submit Button | Event | Yes | Validates fields and persists product and variants |

#### 4.4.2.13 Inventory Management (InventoryManagementPage)

| **Interface** | Inventory Management |
|---|---|
| **Content** | Interface for viewing and updating the stock of product variants |
| **Condition** | Staff or Admin selects Inventory Management in the operations portal |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **variantSelector** | Searchable Select | Long | Yes | Selects target SKU variant |
| **newQuantityInput** | Numeric Input | Integer | Yes | Non-negative integer (>= 0) |
| **updateStockBtn** | Action Button | Event | Yes | Updates inventory.quantity of the variant and refreshes the availability shown to customers |

#### 4.4.2.14 Order Processing (OrderManagementPage)

| **Interface** | Order Processing |
|---|---|
| **Content** | Interface for reviewing orders and updating their statuses |
| **Condition** | Staff or Admin selects Order Management in the operations portal |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **statusFilterTabs** | Tab Bar | OrderStatus | No | Filters orders by current fulfillment stage |
| **nextStatusDropdown** | Select Dropdown | OrderStatus | Yes | Restricts options to valid next statuses: PENDING → CONFIRMED → SHIPPING → DELIVERED, or CANCELLED |
| **saveStatusBtn** | Action Button | Event | Yes | Saves the new status and, where notification is enabled, notifies the customer by email/SMS |

#### 4.4.2.15 Promotion Management (PromotionManagementPage)

| **Interface** | Promotion Management |
|---|---|
| **Content** | Interface for creating, editing, activating and deactivating promotions |
| **Condition** | Admin selects Promotion Management in the operations portal |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **promoCodeInput** | Text Input | String | Yes | Uppercase alphanumeric (4–20 chars), unique across promotions |
| **discountTypeSelect** | Dropdown | Enum | Yes | PERCENTAGE (1–100) or FIXED_AMOUNT (> 0 VND) |
| **minOrderValueInput** | Currency Input | Decimal | No | Minimum order value in VND (>= 0); eligibility condition of the promotion |
| **applicableProductsSelect** | Multi-Select | List<Long> | No | Products the promotion applies to; empty means all products |
| **dateRangePicker** | DateTime Inputs | DateTime | Yes | Enforces endDate > startDate |
| **savePromoBtn** | Submit Button | Event | Yes | Admin-only endpoint (POST/PUT /api/admin/promotions) |

#### 4.4.2.16 Sales Reports (SalesReportPage)

| **Interface** | Sales Reports |
|---|---|
| **Content** | Interface for viewing sales reports and metrics for a selected period |
| **Condition** | Admin selects Sales Reports in the operations portal |
| **Complexity** | Medium |

**Control specification:**

| **Control / Element** | **Control Type** | **Data Type** | **Mandatory** | **Validation & Behavior** |
|---|---|---|---|---|
| **startDate / endDate** | Date Pickers | Date | Yes | Valid date range with startDate <= endDate |
| **reportTypeSelect** | Dropdown | Enum | Yes | Options: REVENUE_SUMMARY, TOP_PRODUCTS, CATEGORY_BREAKDOWN |
| **groupBySelect** | Dropdown | Enum | No | Groups revenue figures by period, for example by day |
| **generateReportBtn** | Action Button | Event | Yes | Admin-only query aggregating paid orders and payment records |

### 4.4.3 Screen Flow

The screen flow diagrams below show the navigation between screens for guests and customers, and for staff and administrators, including the authentication guards and the admin-only pages:

**Guest and Customer Screen Flow:**

![](media/image54.png)

**Staff and Admin Screen Flow:**

![](media/image55.png)

#### Navigation Rules and Access Guards

- **1. Public Entry (Guest):** Any unauthenticated visitor enters via HomePage (/), can browse ProductCatalogPage (/products), inspect ProductPage (/products/:id), and view personalized recommendations without logging in.
- **2. Authentication Guard (Customer Routes):** Attempting to access ShoppingCartPage (/cart), CheckoutPage (/checkout), ProfilePage (/profile), OrderTrackingPage (/orders), or ProductReviewPage (/orders/:id/review) while unauthenticated redirects to LoginPage (/login) and returns to the target screen after login.
- **3. Role-Based Portal Guard (Staff & Admin Routes):** Staff accounts are directed upon login to the Operations Portal with access restricted to ProductManagementPage (/manage/products), InventoryManagementPage (/manage/inventory), and OrderManagementPage (/manage/orders). Admin accounts inherit all Staff views plus exclusive access to PromotionManagementPage (/manage/promotions) and SalesReportPage (/manage/reports). Staff and Admin users can also open ProfilePage and the Logout Confirmation Modal from the portal account menu.
- **4. Session Termination:** Confirming logout in the Logout Confirmation Modal invalidates the active session in the user_session table and immediately redirects the user to LoginPage.

# 5. Conclusion and Future Work

## 5.1 Conclusion

This report has presented the planning, analysis and design of the Online Clothing Shop Management System, a web platform that replaces the manual and fragmented processes still used by many small and medium-sized clothing shops. The system brings product management, inventory, online ordering, payment, order tracking, reviews, promotions and sales reporting together in one place, and serves three groups of users: customers, staff and administrators.

Starting from the business needs and the feasibility analysis, the team identified 15 use cases: 10 for guests and customers (U1-U9 and U11) and 5 for staff and administrators (A1-A5). Each use case was described in detail and modelled with activity and sequence diagrams, and the non-functional requirements were defined for performance, operation, security and cultural aspects. In the design phase, the system was organized according to the Model-View-Controller architecture and specified as 18 Model classes, 16 View classes and 12 Controller classes, a relational database of 16 tables, and 16 user interface screens with their navigation rules and access guards.

Beyond the standard e-commerce functions, the system includes a feature that sets it apart from ordinary online shops: personalized product recommendations based on browsing and purchase history. Together with promotions and sales dashboards, this feature helps the shop attract younger customers and make decisions based on data.

Several challenges were addressed during analysis and design. Keeping inventory accurate required stock to be reserved in a single transaction when an order is created, so that two customers cannot buy the last item at the same time. Customer data and payments had to be protected: passwords are hashed, card details are never stored and payments go through PCI-DSS compliant gateways. Role-based access control separates what customers, staff and administrators can do. Finally, the order and payment design was updated to follow the source code. The delivered system is a local demo with simulated VNPay payments and is not deployed to a production server.

In conclusion, the analysis and design documented in this report give a complete and consistent basis for implementing the system. The resulting platform is expected to reduce manual errors, improve the shopping experience and give shop owners better control over their business.

## 5.2 Future Work

The current design focuses on the core operations of a single online clothing shop. There is still room to make the system more capable and more useful to both customers and shop owners:

- **Smarter Recommendations:** Replace the rule-based approach with machine learning models such as collaborative filtering, and recommend complete outfits instead of single products.
- **Wishlist and Loyalty Program:** Add a wishlist, reward points and membership tiers to encourage repeat purchases.
- **Shipping and Payment Integration:** Connect directly to shipping providers to calculate fees and track parcels automatically, and support more payment methods such as e-wallets and buy-now-pay-later.
- **Customer Support Chatbot:** Provide a chatbot or live chat to answer questions about products, sizes and orders at any time.
- **Advanced Analytics:** Forecast demand and suggest restocking, analyze customer segments, and measure the effectiveness of each promotion.
- **Mobile Application and Omnichannel Sales:** Develop a mobile app with push notifications, and synchronize inventory with physical stores and online marketplaces.

These improvements would help the platform grow together with the business and keep it competitive in the online fashion market.

# References

1. Dennis, A., Wixom, B. H., & Roth, R. M. Systems Analysis and Design, 8th Edition. Wiley.
2. O’Docherty, M. Object-Oriented Analysis and Design: Understanding System Development with UML 2.0. Wiley, 2005.
3. Object Management Group. Unified Modeling Language (UML) Specification, Version 2.5.1, 2017.
4. Government of Vietnam. Decree No. 13/2023/ND-CP of April 17, 2023 on the protection of personal data.
5. Government of Vietnam. Decree No. 52/2013/ND-CP on e-commerce, amended by Decree No. 85/2021/ND-CP.
6. PCI Security Standards Council. Payment Card Industry Data Security Standard (PCI DSS), Version 4.0, 2022.
7. World Wide Web Consortium (W3C). Web Content Accessibility Guidelines (WCAG) 2.1, 2018.
