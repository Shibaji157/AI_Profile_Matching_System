import { useState } from "react";
import axios from "axios";
import "./App.css";


function App() {

  const [userId, setUserId] = useState("U001");

  const [recommendations, setRecommendations] = useState([]);

  const [analytics, setAnalytics] = useState({
    total_feedback: 0,
    accepted: 0,
    rejected: 0,
    acceptance_rate: 0,
    learning_status: "Waiting for user feedback"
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
        `http://127.0.0.1:8000/feedback/analytics/${id}`
      );

      setAnalytics(response.data);

    }

    catch (error) {

      console.error(
        "Analytics error:",
        error
      );

    }

  };


  // =====================================================
  // GET HISTORY
  // =====================================================

  const getHistory = async (id = userId) => {

    try {

      setHistoryLoading(true);

      const response = await axios.get(
        `http://127.0.0.1:8000/feedback/history/${id}`
      );

      setHistory(
        response.data.history || []
      );

    }

    catch (error) {

      console.error(
        "History error:",
        error
      );

      setHistory([]);

    }

    finally {

      setHistoryLoading(false);

    }

  };


  // =====================================================
  // GET RECOMMENDATIONS
  // =====================================================

  const getRecommendations = async () => {

    const currentUserId = userId.trim();


    if (!currentUserId) {

      setError(
        "Please enter a User ID."
      );

      return;

    }


    try {

      setLoading(true);

      setError("");

      setFeedbackMessage("");

      setRecommendations([]);


      // -----------------------------------------------
      // Recommendations
      // -----------------------------------------------

      const response = await axios.get(
        `http://127.0.0.1:8000/recommendation/${currentUserId}`
      );


      setRecommendations(
        response.data
      );


      // -----------------------------------------------
      // Analytics
      // -----------------------------------------------

      await getAnalytics(
        currentUserId
      );


      // -----------------------------------------------
      // History
      // -----------------------------------------------

      await getHistory(
        currentUserId
      );

    }

    catch (error) {

      console.error(error);


      if (
        error.response?.status === 404
      ) {

        setError(
          `User ${currentUserId} was not found. Please enter a valid User ID.`
        );

      }

      else {

        setError(
          "Unable to connect to the AI backend."
        );

      }

    }

    finally {

      setLoading(false);

    }

  };


  // =====================================================
  // SUBMIT FEEDBACK
  // =====================================================

  const submitFeedback = async (
    matchedUserId,
    action
  ) => {

    try {

      setFeedbackLoading(
        matchedUserId
      );

      setFeedbackMessage("");


      // -----------------------------------------------
      // Save feedback
      // -----------------------------------------------

      await axios.post(
        "http://127.0.0.1:8000/feedback/",
        {

          user_id: userId,

          matched_user_id:
            matchedUserId,

          action: action

        }
      );


      // -----------------------------------------------
      // Success message
      // -----------------------------------------------

      setFeedbackMessage(

        action === "accepted"

          ? "✓ Match accepted successfully"

          : "✓ Match rejected successfully"

      );


      // -----------------------------------------------
      // Refresh analytics
      // -----------------------------------------------

      await getAnalytics(
        userId
      );


      // -----------------------------------------------
      // Refresh history
      // -----------------------------------------------

      await getHistory(
        userId
      );


      // -----------------------------------------------
      // Refresh recommendations
      // -----------------------------------------------

      const response = await axios.get(
        `http://127.0.0.1:8000/recommendation/${userId}`
      );


      setRecommendations(
        response.data
      );

    }

    catch (error) {

      console.error(
        "Feedback error:",
        error
      );


      setFeedbackMessage(
        "Failed to submit feedback."
      );

    }

    finally {

      setFeedbackLoading("");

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
            AI POWERED MATCHING
          </div>


          <h1>
            AI Profile Matching System
          </h1>


          <p>
            Intelligent profile compatibility powered by
            AI, NLP, personality analysis and feedback learning.
          </p>

        </div>

      </section>



      {/* =================================================
          SEARCH
      ================================================= */}

      <section className="search-card">

        <h2>
          Find Your Best Matches
        </h2>


        <p>
          Enter a profile ID and let the AI discover
          the most compatible profiles.
        </p>


        <div className="search-box">

          <input

            value={userId}

            onChange={(e) =>
              setUserId(e.target.value)
            }

            placeholder="Enter User ID e.g. U001"

            onKeyDown={(e) => {

              if (e.key === "Enter") {

                getRecommendations();

              }

            }}

          />


          <button
            onClick={getRecommendations}
            disabled={loading}
          >

            {loading
              ? "Analyzing..."
              : "Find Matches 🚀"}

          </button>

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


          <h3>
            AI is analyzing profiles...
          </h3>


          <p>
            Comparing skills, profession, personality
            and location compatibility.
          </p>

        </div>

      )}



      {/* =================================================
          ANALYTICS
      ================================================= */}

      {!loading &&
        recommendations.length > 0 && (

        <section className="analytics-section">

          <div className="section-header">

            <h2>
              🧠 AI Learning Analytics
            </h2>


            <p>
              Your feedback helps improve future recommendations.
            </p>

          </div>


          <div className="analytics-grid">


            <div className="stat-card">

              <span className="stat-icon">
                🎯
              </span>


              <h3>
                {recommendations.length}
              </h3>


              <p>
                Current Matches
              </p>

            </div>



            <div className="stat-card">

              <span className="stat-icon">
                ❤️
              </span>


              <h3>
                {analytics.accepted}
              </h3>


              <p>
                Accepted
              </p>

            </div>



            <div className="stat-card">

              <span className="stat-icon">
                ❌
              </span>


              <h3>
                {analytics.rejected}
              </h3>


              <p>
                Rejected
              </p>

            </div>



            <div className="stat-card">

              <span className="stat-icon">
                📊
              </span>


              <h3>
                {analytics.acceptance_rate}%
              </h3>


              <p>
                Acceptance Rate
              </p>

            </div>

          </div>


          <div className="learning-status">

            <span>
              🧠
            </span>


            <div>

              <strong>
                AI Learning Status
              </strong>


              <p>
                {analytics.learning_status}
              </p>

            </div>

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

            <h2>
              Top AI Recommended Profiles
            </h2>


            <p>
              Ranked using hybrid AI compatibility scoring
              and personalized feedback.
            </p>

          </div>


          <div className="cards">


            {recommendations.map(
              (user, index) => (

                <div
                  className="profile-card"
                  key={user.user_id}
                >


                  <div className="rank-badge">

                    {index === 0
                      ? "🥇 TOP MATCH"
                      : index === 1
                      ? "🥈 GREAT MATCH"
                      : index === 2
                      ? "🥉 GOOD MATCH"
                      : "⭐ MATCH"}

                  </div>



                  <h2>
                    {user.name}
                  </h2>


                  <p className="profile-id">
                    User ID: {user.user_id}
                  </p>


                  <p>
                    <strong>
                      Profession:
                    </strong>{" "}

                    {user.profession}

                  </p>



                  {/* SCORE */}

                  <div className="score-section">

                    <div className="score-header">

                      <span>
                        Compatibility
                      </span>


                      <strong>
                        {user.score}%
                      </strong>

                    </div>


                    <div className="progress">

                      <div
                        className="progress-fill"
                        style={{
                          width: `${user.score}%`
                        }}
                      ></div>

                    </div>

                  </div>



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
                          (factor, i) => (

                            <li key={i}>
                              {factor}
                            </li>

                          )
                        )}

                      </ul>


                      <small>

                        AI confidence:
                        {" "}
                        {user.explanation.confidence}%

                      </small>

                    </div>

                  )}



                  {/* FEEDBACK BUTTONS */}

                  <div className="feedback-buttons">

                    <button

                      className="accept-button"

                      disabled={
                        feedbackLoading ===
                        user.user_id
                      }

                      onClick={() =>
                        submitFeedback(
                          user.user_id,
                          "accepted"
                        )
                      }

                    >

                      {feedbackLoading ===
                      user.user_id

                        ? "Saving..."

                        : "❤️ Accept Match"}

                    </button>



                    <button

                      className="reject-button"

                      disabled={
                        feedbackLoading ===
                        user.user_id
                      }

                      onClick={() =>
                        submitFeedback(
                          user.user_id,
                          "rejected"
                        )
                      }

                    >

                      ❌ Reject

                    </button>

                  </div>

                </div>

              )
            )}

          </div>

        </section>

      )}



      {/* =================================================
          RECOMMENDATION HISTORY
      ================================================= */}

      {recommendations.length > 0 && (

        <section className="history-section">

          <div className="section-title">

            <h2>
              📜 Recommendation History
            </h2>


            <p>
              Your previous AI matching decisions.
            </p>

          </div>


          {historyLoading ? (

            <div className="history-loading">

              Loading history...

            </div>

          ) : history.length === 0 ? (

            <div className="empty-history">

              No feedback history yet.

            </div>

          ) : (

            <div className="history-list">

              {history.map(
                (item, index) => (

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
                        User ID: {item.user_id}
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

                )
              )}

            </div>

          )}

        </section>

      )}



      {/* =================================================
          FOOTER
      ================================================= */}

      <footer>

        <p>
          AI Profile Matching System •
          Hybrid AI Recommendation Engine
        </p>

      </footer>

    </div>

  );

}


export default App;