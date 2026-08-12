import { useState } from "react";
import axios from "axios";
import "./App.css";

const API_BASE_URL = "https://aiprofilematchingsystem-production.up.railway.app";

function App() {
  const [userId, setUserId] = useState("U001");

  const [recommendations, setRecommendations] = useState([]);

  const [analytics, setAnalytics] = useState({
    total_feedback: 0,
    accepted: 0,
    rejected: 0,
    acceptance_rate: 0,
    learning_status: "Waiting for user feedback",
  });

  const [history, setHistory] = useState([]);

  const [loading, setLoading] = useState(false);

  const [historyLoading, setHistoryLoading] = useState(false);

  const [error, setError] = useState("");

  const [feedbackLoading, setFeedbackLoading] = useState("");

  const [feedbackMessage, setFeedbackMessage] = useState("");

  // =====================================================
  // GET ANALYTICS
  // =====================================================

  const getAnalytics = async (id = userId) => {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/feedback/analytics/${id}`
      );

      setAnalytics({
        total_feedback: response.data.total_feedback ?? 0,
        accepted: response.data.accepted ?? 0,
        rejected: response.data.rejected ?? 0,
        acceptance_rate: response.data.acceptance_rate ?? 0,
        learning_status:
          response.data.learning_status ||
          "Waiting for user feedback",
      });
    } catch (error) {
      console.error("Analytics error:", error);
    }
  };

  // =====================================================
  // GET HISTORY
  // =====================================================

  const getHistory = async (id = userId) => {
    try {
      setHistoryLoading(true);

      const response = await axios.get(
        `${API_BASE_URL}/feedback/history/${id}`
      );

      setHistory(response.data.history || []);
    } catch (error) {
      console.error("History error:", error);
      setHistory([]);
    } finally {
      setHistoryLoading(false);
    }
  };

  // =====================================================
  // GET RECOMMENDATIONS
  // =====================================================

  const getRecommendations = async () => {
    const currentUserId = userId.trim().toUpperCase();

    if (!currentUserId) {
      setError("Please enter a User ID.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setFeedbackMessage("");

      const response = await axios.get(
        `${API_BASE_URL}/recommendation/${currentUserId}`
      );

      setRecommendations(response.data);

      await Promise.all([
        getAnalytics(currentUserId),
        getHistory(currentUserId),
      ]);
    } catch (error) {
      console.error("Recommendation error:", error);

      if (error.response?.status === 404) {
        setError(
          `User ${currentUserId} was not found. Please enter a valid User ID.`
        );
      } else {
        setError(
          "Unable to connect to the AI backend. Make sure FastAPI is running."
        );
      }

      setRecommendations([]);
    } finally {
      setLoading(false);
    }
  };

  // =====================================================
  // SUBMIT FEEDBACK
  // =====================================================

  const submitFeedback = async (matchedUserId, action) => {
    const currentUserId = userId.trim().toUpperCase();

    try {
      setFeedbackLoading(matchedUserId);
      setFeedbackMessage("");
      setError("");

      await axios.post(`${API_BASE_URL}/feedback/`, {
        user_id: currentUserId,
        matched_user_id: matchedUserId,
        action,
      });

      setFeedbackMessage(
        action === "accepted"
          ? "✓ Match accepted — AI preference learning updated."
          : "✓ Match rejected — AI preference learning updated."
      );

      // Refresh analytics, history and recommendations
      await Promise.all([
        getAnalytics(currentUserId),
        getHistory(currentUserId),
      ]);

      const response = await axios.get(
        `${API_BASE_URL}/recommendation/${currentUserId}`
      );

      setRecommendations(response.data);
    } catch (error) {
      console.error("Feedback error:", error);

      setFeedbackMessage(
        "Failed to submit feedback. Please make sure the backend is running."
      );
    } finally {
      setFeedbackLoading("");
    }
  };

  // =====================================================
  // ENTER KEY HANDLER
  // =====================================================

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !loading) {
      getRecommendations();
    }
  };

  return (
    <div className="app">
      {/* =================================================
          HERO
      ================================================= */}

      <section className="hero">
        <div className="hero-content">
          <div className="ai-badge">
            ✦ AI POWERED MATCHING
          </div>

          <h1>
            AI Profile Matching System
          </h1>

          <p>
            Discover intelligent profile recommendations using
            NLP similarity, personality compatibility, location
            intelligence and continuous feedback learning.
          </p>

          <div className="hero-features">
            <span>🧠 NLP Intelligence</span>
            <span>🎯 Hybrid Scoring</span>
            <span>🔄 Feedback Learning</span>
          </div>
        </div>
      </section>

      {/* =================================================
          SEARCH
      ================================================= */}

      <section className="search-card">
        <div className="search-header">
          <span className="search-icon">🔎</span>

          <div>
            <h2>Find Your Best Matches</h2>

            <p>
              Enter a profile ID and let the AI discover the
              most compatible profiles.
            </p>
          </div>
        </div>

        <div className="search-box">
          <input
            value={userId}
            onChange={(event) =>
              setUserId(event.target.value.toUpperCase())
            }
            onKeyDown={handleKeyDown}
            placeholder="Enter User ID e.g. U001"
            disabled={loading}
          />

          <button
            onClick={getRecommendations}
            disabled={loading}
          >
            {loading ? "Analyzing..." : "Find Matches 🚀"}
          </button>
        </div>

        <div className="search-hint">
          Try IDs such as <strong>U001</strong>,{" "}
          <strong>U010</strong> or <strong>U050</strong>.
        </div>

        {error && (
          <div className="error-message">
            ⚠️ {error}
          </div>
        )}
      </section>

      {/* =================================================
          LOADING
      ================================================= */}

      {loading && (
        <div className="loader">
          <div className="spinner"></div>

          <h3>AI is analyzing profiles...</h3>

          <p>
            Comparing skills, profession, personality,
            location and previous feedback.
          </p>
        </div>
      )}

      {/* =================================================
          ANALYTICS
      ================================================= */}

      {!loading && recommendations.length > 0 && (
        <section className="analytics-section">
          <div className="section-header">
            <div>
              <span className="section-label">
                INTELLIGENCE DASHBOARD
              </span>

              <h2>🧠 AI Learning Analytics</h2>

              <p>
                Your feedback helps the recommendation engine
                personalize future matches.
              </p>
            </div>
          </div>

          <div className="analytics-grid">
            <div className="stat-card">
              <span className="stat-icon">🎯</span>

              <h3>{recommendations.length}</h3>

              <p>Current Matches</p>
            </div>

            <div className="stat-card">
              <span className="stat-icon">❤️</span>

              <h3>{analytics.accepted}</h3>

              <p>Accepted</p>
            </div>

            <div className="stat-card">
              <span className="stat-icon">❌</span>

              <h3>{analytics.rejected}</h3>

              <p>Rejected</p>
            </div>

            <div className="stat-card">
              <span className="stat-icon">📊</span>

              <h3>{analytics.acceptance_rate}%</h3>

              <p>Acceptance Rate</p>
            </div>
          </div>

          <div className="learning-status">
            <span className="learning-icon">🧠</span>

            <div>
              <strong>AI Learning Status</strong>

              <p>
                {analytics.learning_status}
              </p>
            </div>

            <span className="learning-indicator">
              ● Active
            </span>
          </div>
        </section>
      )}

      {/* =================================================
          FEEDBACK MESSAGE
      ================================================= */}

      {feedbackMessage && (
        <div className="feedback-message">
          {feedbackMessage}
        </div>
      )}

      {/* =================================================
          RECOMMENDATIONS
      ================================================= */}

      {recommendations.length > 0 && (
        <section className="recommendations-section">
          <div className="section-title">
            <span className="section-label">
              AI RECOMMENDATIONS
            </span>

            <h2>Top AI Recommended Profiles</h2>

            <p>
              Profiles ranked using hybrid AI compatibility
              scoring and personalized feedback.
            </p>
          </div>

          <div className="cards">
            {recommendations.map((user, index) => {
              const breakdown = user.score_breakdown || {};

              return (
                <div
                  className={`profile-card ${
                    index === 0 ? "top-profile-card" : ""
                  }`}
                  key={user.user_id}
                >
                  {/* Rank */}

                  <div className="rank-badge">
                    {index === 0
                      ? "🥇 TOP MATCH"
                      : index === 1
                      ? "🥈 GREAT MATCH"
                      : index === 2
                      ? "🥉 GOOD MATCH"
                      : "⭐ MATCH"}
                  </div>

                  {/* Profile */}

                  <div className="profile-header">
                    <div className="avatar">
                      {user.name
                        ?.charAt(0)
                        .toUpperCase()}
                    </div>

                    <div>
                      <h2>{user.name}</h2>

                      <p className="profile-id">
                        {user.user_id}
                      </p>
                    </div>
                  </div>

                  <div className="profession">
                    💼 {user.profession}
                  </div>

                  {/* SCORE */}

                  <div className="score-section">
                    <div className="score-header">
                      <span>AI Compatibility Score</span>

                      <strong>{user.score}%</strong>
                    </div>

                    <div className="progress">
                      <div
                        className="progress-fill"
                        style={{
                          width: `${Math.min(
                            100,
                            Math.max(0, user.score)
                          )}%`,
                        }}
                      ></div>
                    </div>
                  </div>

                  {/* SCORE BREAKDOWN */}

                  {user.score_breakdown && (
                    <div className="score-breakdown">
                      <h4>
                        📊 Compatibility Breakdown
                      </h4>

                      <div className="breakdown-grid">
                        <div>
                          <span>NLP Similarity</span>

                          <strong>
                            {breakdown.nlp_similarity}%
                          </strong>
                        </div>

                        <div>
                          <span>MBTI Compatibility</span>

                          <strong>
                            {breakdown.mbti_compatibility}%
                          </strong>
                        </div>

                        <div>
                          <span>Location</span>

                          <strong>
                            {breakdown.location_compatibility}%
                          </strong>
                        </div>

                        <div>
                          <span>AI Base Score</span>

                          <strong>
                            {breakdown.base_ai_score}%
                          </strong>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* EXPLANATION */}

                  {user.explanation && (
                    <div className="explanation">
                      <h4>
                        🧠 Why AI selected this profile
                      </h4>

                      <p>
                        {user.explanation.reason}
                      </p>

                      <ul>
                        {user.explanation.factors?.map(
                          (factor, factorIndex) => (
                            <li key={factorIndex}>
                              {factor}
                            </li>
                          )
                        )}
                      </ul>

                      <div className="confidence">
                        <span>
                          AI Confidence
                        </span>

                        <strong>
                          {user.explanation.confidence}%
                        </strong>
                      </div>
                    </div>
                  )}

                  {/* FEEDBACK */}

                  <div className="feedback-buttons">
                    <button
                      className="accept-button"
                      disabled={
                        feedbackLoading === user.user_id
                      }
                      onClick={() =>
                        submitFeedback(
                          user.user_id,
                          "accepted"
                        )
                      }
                    >
                      {feedbackLoading === user.user_id
                        ? "Saving..."
                        : "❤️ Accept Match"}
                    </button>

                    <button
                      className="reject-button"
                      disabled={
                        feedbackLoading === user.user_id
                      }
                      onClick={() =>
                        submitFeedback(
                          user.user_id,
                          "rejected"
                        )
                      }
                    >
                      {feedbackLoading === user.user_id
                        ? "Saving..."
                        : "❌ Reject"}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* =================================================
          RECOMMENDATION HISTORY
      ================================================= */}

      {recommendations.length > 0 && (
        <section className="history-section">
          <div className="section-title">
            <span className="section-label">
              FEEDBACK MEMORY
            </span>

            <h2>📜 Recommendation History</h2>

            <p>
              Previous decisions used by the AI to improve
              personalization.
            </p>
          </div>

          {historyLoading ? (
            <div className="history-loading">
              Loading feedback history...
            </div>
          ) : history.length === 0 ? (
            <div className="empty-history">
              <div>🧠</div>

              <h3>No feedback history yet</h3>

              <p>
                Accept or reject a recommendation to start
                teaching the AI your preferences.
              </p>
            </div>
          ) : (
            <div className="history-list">
              {history.map((item, index) => (
                <div
                  className="history-card"
                  key={`${item.matched_user_id}-${index}`}
                >
                  <div className="history-icon">
                    {item.action === "accepted"
                      ? "❤️"
                      : "❌"}
                  </div>

                  <div className="history-info">
                    <h3>
                      {item.matched_user_id}
                    </h3>

                    <p>
                      Profile interaction for{" "}
                      {item.user_id}
                    </p>
                  </div>

                  <div
                    className={
                      item.action === "accepted"
                        ? "history-status accepted"
                        : "history-status rejected"
                    }
                  >
                    {item.action === "accepted"
                      ? "Match Accepted"
                      : "Match Rejected"}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      {/* =================================================
          EMPTY INITIAL STATE
      ================================================= */}

      {!loading &&
        recommendations.length === 0 &&
        !error && (
          <section className="empty-state">
            <div className="empty-state-icon">
              🤖
            </div>

            <h2>Ready to find your matches?</h2>

            <p>
              Enter a valid profile ID above and let the
              Hybrid AI Recommendation Engine do the work.
            </p>

            <div className="empty-state-features">
              <span>✓ NLP Similarity</span>
              <span>✓ MBTI Compatibility</span>
              <span>✓ Location Matching</span>
              <span>✓ Feedback Learning</span>
            </div>
          </section>
        )}

      {/* =================================================
          FOOTER
      ================================================= */}

      <footer>
        <div>
          <strong>
            AI Profile Matching System
          </strong>

          <p>
            Hybrid AI Recommendation Engine
          </p>
        </div>

        <div className="footer-tech">
          <span>React</span>
          <span>FastAPI</span>
          <span>NLP</span>
          <span>Machine Learning</span>
        </div>
      </footer>
    </div>
  );
}

export default App;