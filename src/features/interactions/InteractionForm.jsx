import { useMemo, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { addInteraction, clearInteractionError } from './interactionSlice';
import './InteractionForm.css';

const initialFormState = {
  doctorName: '',
  date: new Date().toISOString().split('T')[0],
  time: new Date().toTimeString().slice(0, 5),
  interactionType: 'meeting',
  attendeesNames: '',
  sentiment: 'neutral',
  productDiscussed: '',
  notes: '',
  outcome: '',
};

function InteractionForm() {
  const dispatch = useDispatch();
  const { loading, error } = useSelector((state) => state.interaction);
  const [formData, setFormData] = useState(initialFormState);
  const [successMessage, setSuccessMessage] = useState('');

  const isFormValid = useMemo(() => {
    return (
      formData.doctorName.trim() &&
      formData.date &&
      formData.time &&
      formData.interactionType.trim() &&
      formData.sentiment.trim() &&
      formData.productDiscussed.trim() &&
      formData.notes.trim() &&
      formData.outcome.trim()
    );
  }, [formData]);

  const handleChange = (event) => {
    const { name, value } = event.target;

    if (error) {
      dispatch(clearInteractionError());
    }

    setSuccessMessage('');
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    const resultAction = await dispatch(addInteraction(formData));

    if (addInteraction.fulfilled.match(resultAction)) {
      setFormData(initialFormState);
      setSuccessMessage('Interaction logged successfully.');
    }
  };

  return (
    <section className="card interaction-form-card">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Structured Input</p>
          <h2>Log HCP interaction</h2>
        </div>
        <span className="status-pill">Manual Entry</span>
      </div>

      <form className="interaction-form" onSubmit={handleSubmit}>
        <label>
          Doctor Name
          <input
            type="text"
            name="doctorName"
            placeholder="Dr. Sarah Lee"
            value={formData.doctorName}
            onChange={handleChange}
          />
        </label>

        <label>
          Date
          <input type="date" name="date" value={formData.date} onChange={handleChange} />
        </label>

        <label>
          Time
          <input type="time" name="time" value={formData.time} onChange={handleChange} />
        </label>

        <label>
          Interaction Type
          <select
            name="interactionType"
            value={formData.interactionType}
            onChange={handleChange}
          >
            <option value="meeting">Meeting</option>
            <option value="surgery">Surgery</option>
            <option value="rounding">Rounding</option>
            <option value="conference">Conference</option>
            <option value="call">Call</option>
            <option value="follow-up">Follow-up</option>
          </select>
        </label>

        <label>
          Attendees Names
          <input
            type="text"
            name="attendeesNames"
            placeholder="Dr. Sarah Lee, Nurse Anita, Rep John"
            value={formData.attendeesNames}
            onChange={handleChange}
          />
        </label>

        <label>
          Observed / Inferred Sentiment
          <select name="sentiment" value={formData.sentiment} onChange={handleChange}>
            <option value="positive">Positive</option>
            <option value="neutral">Neutral</option>
            <option value="negative">Negative</option>
          </select>
        </label>

        <label>
          Product Discussed
          <input
            type="text"
            name="productDiscussed"
            placeholder="CardioPlus"
            value={formData.productDiscussed}
            onChange={handleChange}
          />
        </label>

        <label>
          Notes
          <textarea
            name="notes"
            rows="4"
            placeholder="Summarize key discussion points, objections, and next steps."
            value={formData.notes}
            onChange={handleChange}
          />
        </label>

        <label>
          Outcome
          <input
            type="text"
            name="outcome"
            placeholder="Follow-up requested"
            value={formData.outcome}
            onChange={handleChange}
          />
        </label>

        {successMessage ? <p className="form-success">{successMessage}</p> : null}
        {error ? <p className="form-error">{error}</p> : null}

        <button className="primary-button" type="submit" disabled={!isFormValid || loading}>
          {loading ? 'Saving...' : 'Submit Interaction'}
        </button>
      </form>
    </section>
  );
}

export default InteractionForm;
