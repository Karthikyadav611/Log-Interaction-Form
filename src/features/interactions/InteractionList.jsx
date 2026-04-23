import { useEffect, useRef } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions } from './interactionSlice';
import './InteractionList.css';

function InteractionList() {
  const dispatch = useDispatch();
  const { interactions, loading, error } = useSelector((state) => state.interaction);
  const hasFetchedRef = useRef(false);

  useEffect(() => {
    if (hasFetchedRef.current) {
      return;
    }

    hasFetchedRef.current = true;
    dispatch(fetchInteractions());
  }, [dispatch]);

  return (
    <section className="card interaction-list-card">
      <div className="section-heading interaction-list-header">
        <div>
          <p className="eyebrow">Recent Activity</p>
          <h2>Interaction log</h2>
        </div>
        <button
          className="secondary-button"
          type="button"
          onClick={() => dispatch(fetchInteractions())}
          disabled={loading}
        >
          {loading ? 'Refreshing...' : 'Refresh'}
        </button>
      </div>

      {error ? <p className="form-error">{error}</p> : null}

      <div className="interaction-list-grid interaction-list-grid-header">
        <span>Doctor Name</span>
        <span>Interaction</span>
        <span>Product</span>
        <span>Sentiment</span>
        <span>Date & Time</span>
      </div>

      {loading && interactions.length === 0 ? (
        <div className="list-state">
          <div className="spinner" />
          <p>Loading interactions...</p>
        </div>
      ) : null}

      {!loading && interactions.length === 0 ? (
        <div className="list-state empty-state">
          <h3>No interactions yet</h3>
          <p>Your logged visits and follow-ups will appear here.</p>
        </div>
      ) : null}

      {interactions.length > 0 ? (
        <div className="interaction-list-table">
          {interactions.map((interaction) => (
            <article className="interaction-list-grid interaction-list-row" key={interaction.id}>
              <span>{interaction.doctorName || 'N/A'}</span>
              <span>{interaction.interactionType || 'N/A'}</span>
              <span>{interaction.productDiscussed || 'N/A'}</span>
              <span>{interaction.sentiment || 'N/A'}</span>
              <span>{interaction.date || 'N/A'} {interaction.time || ''}</span>
              <span className="interaction-row-detail">
                Outcome: {interaction.outcome || 'N/A'}
              </span>
              <span className="interaction-row-detail">
                Attendees: {interaction.attendeesNames || 'N/A'}
              </span>
            </article>
          ))}
        </div>
      ) : null}
    </section>
  );
}

export default InteractionList;
