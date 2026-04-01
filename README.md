# TicketGenie
Ticket Genie is a modern, AI-powered customer support system designed to streamline how businesses handle support tickets. It combines AI automation with human oversight to ensure fast, accurate, and personalized responses to customer complaints and inquiries.


Key Features
User Ticket Submission:
Customers can submit complaints or requests via a simple and intuitive web interface. Each ticket captures the user’s email and detailed description of the issue.
AI-Powered Reply Generation:
The system automatically generates suggested responses using AI. Agents can review these suggestions, modify them if necessary, and approve them before sending. This ensures faster response times without compromising quality.
Agent Dashboard:
Agents have access to a streamlined dashboard where tickets are organized into Pending, Replied, and Skipped tabs. Each ticket expands into a detailed view showing the complaint, AI reply, and status. Agents can generate AI replies, approve them, or mark tickets as skipped for later review.
Email Delivery:
Approved AI responses are automatically emailed to the customer, ensuring smooth and real-time communication. This functionality leverages SMTP integration in the backend, allowing for automated delivery once the agent approves a reply.
Session Management & Security:
Agents log in securely, and their sessions are managed using Streamlit’s session_state. The dashboard hides sensitive elements when not logged in, and a logout button ensures agents can safely exit and return to the home page.
Database-Driven Workflow:
All tickets, replies, and statuses are stored in a PostgreSQL database. Tickets have statuses like Pending, Approved, and Skipped, which helps agents prioritize and manage their workflow efficiently.
Modern Tech Stack:
Backend: FastAPI with RESTful APIs
Frontend: Streamlit for a responsive, interactive UI
Database: PostgreSQL with SQLAlchemy ORM
Email Automation: SMTP for sending approved AI replies

Ticket Genie is designed to demonstrate a realistic AI-assisted workflow for customer support teams. It balances automation with human oversight, making it a strong portfolio project for AI, backend, and full-stack development enthusiasts.
