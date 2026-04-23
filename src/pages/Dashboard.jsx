import Navbar from '../components/Navbar';
import ChatBox from '../features/interactions/ChatBox';
import InteractionForm from '../features/interactions/InteractionForm';
import InteractionList from '../features/interactions/InteractionList';
import './Dashboard.css';

function Dashboard() {
  return (
    <main className="dashboard-page">
      <Navbar />

      <section className="dashboard-hero">
        <div>
          <p className="eyebrow">Field Team Command Center</p>
          <h2>Track every doctor interaction with structure and speed.</h2>
        </div>
        <p>
          Use the AI workspace to capture natural-language updates or log precise interaction
          details manually. Everything stays visible in one operational dashboard.
        </p>
      </section>

      <section className="dashboard-top-grid">
        <InteractionForm />
        <ChatBox />
      </section>

      <InteractionList />
    </main>
  );
}

export default Dashboard;
