
import { useState, useEffect } from "react";
import {
  ArrowRight, ArrowUpRight, Menu, X, Sparkles,
  Check, MessageCircle, Send, Bot,
  Headphones, Mic, Video, ShieldCheck, Plus, Minus
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

const equipment = [
  {
    id: "projector",
    name: "HD Projector",
    category: "Visual Equipment",
    price: 1200,
    icon: Video,
    image: "https://images.unsplash.com/photo-1478720568477-152d9b164e26?w=900"
  },
  {
    id: "speaker",
    name: "Professional Speaker",
    category: "Audio Equipment",
    price: 900,
    icon: Headphones,
    image: "https://images.unsplash.com/photo-1593078166036-9f5d7b3d3c7e?w=900"
  },
  {
    id: "microphone",
    name: "Wireless Microphone",
    category: "Audio Equipment",
    price: 350,
    icon: Mic,
    image: "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?w=900"
  }
];

function App() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [selected, setSelected] = useState({});
  const [booking, setBooking] = useState({
    name: "",
    date: "",
    venue: "",
    days: 1
  });

  const [chatOpen, setChatOpen] = useState(false);
  const [chatInput, setChatInput] = useState("");
  const [messages, setMessages] = useState([
    {
      from: "bot",
      text: "Hello! I'm EventNest AI. I can help you find the right equipment for your event. What are you planning?"
    }
  ]);

  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [bookingId, setBookingId] = useState(null);
  const [requestStatus, setRequestStatus] = useState("");
  const [statusMessage, setStatusMessage] = useState("");
  const [invoice, setInvoice] = useState(null);

  const totalItems = Object.values(selected).reduce(
    (a, b) => a + b,
    0
  );

  const total = equipment.reduce(
    (sum, item) =>
      sum + item.price * (selected[item.id] || 0) * booking.days,
    0
  );

  // Update the quantity of selected equipment
  const updateQuantity = (id, change) => {
    setSelected(prev => {
      const next = { ...prev };
      const quantity = (next[id] || 0) + change;

      if (quantity <= 0) {
        delete next[id];
      } else {
        next[id] = Math.min(quantity, 20);
      }

      return next;
    });

    setSubmitted(false);
  };

  // Send a message in the website chat interface
  const sendMessage = () => {
    if (!chatInput.trim()) return;

    setMessages(prev => [
      ...prev,
      { from: "user", text: chatInput },
      {
        from: "bot",
        text: "Thanks for reaching out! I can help with equipment rentals, pricing and booking. The booking approval system is connected. AI chat integration is a separate next step."
      }
    ]);

    setChatInput("");
  };

  // Submit the booking to the Python backend
  const submitBooking = async (e) => {
    e.preventDefault();

    setError("");

    if (!totalItems) {
      setError("Please select at least one equipment item.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/bookings`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          name: booking.name.trim(),
          date: booking.date,
          venue: booking.venue.trim(),
          days: Number(booking.days),
          items: selected
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to submit your booking. Please try again."
        );
      }

      setBookingId(data.booking_id);
      setRequestStatus(data.status || "pending");
      setStatusMessage(
        data.message || "Your request is waiting for owner approval."
      );
      setInvoice(null);
      setSubmitted(true);

    } catch (err) {
      setError(
        err.message || "Could not connect to EventNest AI. Please check the backend."
      );
    } finally {
      setLoading(false);
    }
  };

  // Automatically check the booking status after submission
  useEffect(() => {
    if (!bookingId || requestStatus !== "pending") return;

    let isActive = true;

    const checkBookingStatus = async () => {
      try {
        const response = await fetch(
          `${API_URL}/bookings/${bookingId}`
        );

        if (!response.ok) return;

        const data = await response.json();

        if (!isActive) return;

        setRequestStatus(data.status);
        setStatusMessage(data.message || "");
        setInvoice(data.invoice || null);

      } catch (err) {
        console.error("Booking status check failed:", err);
      }
    };

    checkBookingStatus();

    const interval = setInterval(checkBookingStatus, 3000);

    return () => {
      isActive = false;
      clearInterval(interval);
    };
  }, [bookingId, requestStatus]);

  // Reset the form for a new booking
  const startNewBooking = () => {
    setSubmitted(false);
    setSelected({});
    setBooking({
      name: "",
      date: "",
      venue: "",
      days: 1
    });
    setBookingId(null);
    setRequestStatus("");
    setStatusMessage("");
    setInvoice(null);
    setError("");
  };

  const today = new Date().toLocaleDateString("en-CA");

  return (
    <div className="site">

      {/* NAVIGATION */}
      <nav className="navbar">
        <a href="#home" className="brand">
          <span className="brand-mark"><Sparkles size={21}/></span>
          <span>
            eventnest<span className="brand-dot">.</span>
            <small>AI EVENT RENTALS</small>
          </span>
        </a>

        <div className={`nav-links ${menuOpen ? "open" : ""}`}>
          <a href="#home" onClick={() => setMenuOpen(false)}>Home</a>
          <a href="#equipment" onClick={() => setMenuOpen(false)}>Equipment</a>
          <a href="#how" onClick={() => setMenuOpen(false)}>How it works</a>
          <a href="#booking" onClick={() => setMenuOpen(false)}>Book now</a>
        </div>

        <a className="nav-cta" href="#booking">
          Plan your event <ArrowUpRight size={16}/>
        </a>

        <button
          className="mobile-menu"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle menu"
        >
          {menuOpen ? <X/> : <Menu/>}
        </button>
      </nav>

      <main>

        {/* HERO */}
        <section className="hero" id="home">
          <div className="hero-content">
            <div className="eyebrow">
              <span className="live-dot"/>
              YOUR EVENT, BEAUTIFULLY EQUIPPED
            </div>

            <h1>
              Every great event<br/>
              starts with a <em>little</em><br/>
              <span>magic.</span>
            </h1>

            <p className="hero-description">
              From intimate gatherings to grand celebrations,
              find the equipment you need to make every moment unforgettable.
            </p>

            <div className="hero-actions">
              <a href="#equipment" className="primary-btn">
                Explore equipment <ArrowRight size={17}/>
              </a>
              <a href="#how" className="text-btn">
                How it works <ArrowUpRight size={16}/>
              </a>
            </div>

            <div className="hero-proof">
              <div className="avatar-stack">
                <span>S</span><span>A</span><span>R</span>
              </div>
              <div>
                <strong>Simple. Smart. Seamless.</strong>
                <small>Powered by EventNest AI</small>
              </div>
            </div>
          </div>

          <div className="hero-visual">
            <div className="hero-image">
              <img
                src="https://images.unsplash.com/photo-1511795409834-ef04bbd61622?w=1200"
                alt="Beautifully arranged event venue"
              />
              <div className="image-caption">
                <span>✳</span>
                <div>
                  <strong>Make it memorable</strong>
                  <small>We'll handle the details</small>
                </div>
              </div>
            </div>

            <div className="floating-card">
              <Sparkles size={18}/>
              <div>
                <strong>AI-powered planning</strong>
                <small>Your event, made effortless</small>
              </div>
            </div>

            <div className="hero-number">
              01 <span>/ THE EXPERIENCE</span>
            </div>
          </div>

          <div className="hero-side-label">
            THOUGHTFULLY CURATED EVENT ESSENTIALS
          </div>
        </section>

        {/* TRUST STRIP */}
        <section className="trust-strip">
          <span>MADE FOR MOMENTS THAT MATTER</span>
          <div><ShieldCheck size={17}/> Easy booking</div>
          <div><Sparkles size={17}/> AI-assisted planning</div>
          <div><Check size={17}/> Owner-approved rentals</div>
        </section>

        {/* EQUIPMENT */}
        <section className="section equipment-section" id="equipment">
          <div className="section-heading">
            <div>
              <span className="eyebrow">THE COLLECTION · 01</span>
              <h2>
                Everything you need.<br/>
                <em>Nothing you don't.</em>
              </h2>
            </div>

            <p>
              Thoughtfully selected essentials to bring your event to life.
              Choose what you need and let us take care of the rest.
            </p>
          </div>

          <div className="equipment-grid">
            {equipment.map((item, index) => (
              <article className="equipment-card" key={item.id}>
                <div className="product-image">
                  <img src={item.image} alt={item.name}/>
                  <span className="product-number">0{index + 1}</span>
                  <button
                    className="add-product"
                    onClick={() => updateQuantity(item.id, 1)}
                    aria-label={`Add ${item.name}`}
                  >
                    <Plus/>
                  </button>
                </div>

                <div className="product-info">
                  <span>{item.category}</span>
                  <h3>{item.name}</h3>

                  <div className="product-bottom">
                    <strong>
                      ₹{item.price.toLocaleString("en-IN")}
                      <small> / day</small>
                    </strong>

                    {selected[item.id] > 0 ? (
                      <div className="quantity-control">
                        <button onClick={() => updateQuantity(item.id, -1)}>
                          <Minus size={13}/>
                        </button>
                        <b>{selected[item.id]}</b>
                        <button onClick={() => updateQuantity(item.id, 1)}>
                          <Plus size={13}/>
                        </button>
                      </div>
                    ) : (
                      <button
                        className="select-link"
                        onClick={() => updateQuantity(item.id, 1)}
                      >
                        Select <ArrowUpRight size={15}/>
                      </button>
                    )}
                  </div>
                </div>
              </article>
            ))}
          </div>

          <div className="catalogue-note">
            <Sparkles size={16}/>
            More event essentials coming soon. Have a special request?
            Ask our AI assistant.
          </div>
        </section>

        {/* HOW IT WORKS */}
        <section className="story-section" id="how">
          <div className="story-image">
            <img
              src="https://images.unsplash.com/photo-1507504031003-b417219a0fde?w=1000"
              alt="Warm event celebration"
            />
            <span className="story-stamp">
              MAKE<br/>IT<br/>MATTER.
            </span>
          </div>

          <div className="story-content">
            <span className="eyebrow">THE EVENTNEST WAY · 02</span>
            <h2>
              Less planning.<br/>
              <em>More celebrating.</em>
            </h2>

            <p>
              We believe organising an event should feel just as special
              as the event itself. Our AI-assisted rental experience keeps
              things simple, transparent and personal.
            </p>

            <div className="steps">
              <div>
                <span>01</span>
                <div>
                  <strong>Choose your essentials</strong>
                  <small>Browse equipment and select quantities.</small>
                </div>
              </div>
              <div>
                <span>02</span>
                <div>
                  <strong>Tell us about your event</strong>
                  <small>Share your date, venue and rental duration.</small>
                </div>
              </div>
              <div>
                <span>03</span>
                <div>
                  <strong>Get owner approval</strong>
                  <small>Your request is reviewed before confirmation.</small>
                </div>
              </div>
              <div>
                <span>04</span>
                <div>
                  <strong>You're all set</strong>
                  <small>Receive your booking confirmation and invoice.</small>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* BOOKING */}
        <section className="booking-section" id="booking">
          <div className="booking-intro">
            <span className="eyebrow">LET'S MAKE IT HAPPEN · 03</span>
            <h2>
              Your event.<br/>
              <em>Your way.</em>
            </h2>

            <p>
              A few details are all we need to get started.
              Build your rental list and see your estimated total instantly.
            </p>

            <div className="booking-assurance">
              <ShieldCheck/>
              <span>
                <strong>No surprises.</strong>
                <small>
                  Transparent per-day pricing. Owner approval before confirmation.
                </small>
              </span>
            </div>
          </div>

          <div className="booking-panel">
            <div className="panel-top">
              <span>YOUR RENTAL REQUEST</span>
              <span className="panel-step">01 — 02</span>
            </div>

            {submitted ? (
              <div className="success-state">

                {requestStatus === "pending" && (
                  <>
                    <div className="success-icon">
                      <Sparkles size={30}/>
                    </div>
                    <h3>Request submitted, {booking.name.split(" ")[0]}!</h3>
                    <p>
                      {statusMessage || "Your request is waiting for owner approval."}
                    </p>
                    <p>
                      Your booking reference:
                      <strong> {bookingId}</strong>
                    </p>
                    <p>
                      <strong>Estimated total: ₹{total.toLocaleString("en-IN")}</strong>
                    </p>
                    <p>
                      Please wait while the owner reviews your request.
                      This page will update automatically.
                    </p>
                    <div className="form-label">WAITING FOR OWNER APPROVAL...</div>
                  </>
                )}

                {requestStatus === "approved" && (
                  <>
                    <div className="success-icon">
                      <Check size={30}/>
                    </div>
                    <h3>You're approved, {booking.name.split(" ")[0]}!</h3>
                    <p>
                      {statusMessage || "Your rental request has been approved."}
                    </p>
                    <p>
                      <strong>Booking reference: {bookingId}</strong>
                    </p>
                    {invoice && (
                      <div className="invoice-display">
                        <strong>Invoice details</strong>
                        <pre>
                          {typeof invoice === "string"
                            ? invoice
                            : JSON.stringify(invoice, null, 2)}
                        </pre>
                      </div>
                    )}
                    <button className="primary-btn" onClick={startNewBooking}>
                      Make another booking <ArrowRight size={16}/>
                    </button>
                  </>
                )}

                {requestStatus === "declined" && (
                  <>
                    <div className="success-icon">
                      <X size={30}/>
                    </div>
                    <h3>Request not approved</h3>
                    <p>
                      {statusMessage || "The owner declined this rental request."}
                    </p>
                    <p>
                      You can edit your request and try again.
                    </p>
                    <button
                      className="primary-btn"
                      onClick={startNewBooking}
                    >
                      Create another request <ArrowRight size={16}/>
                    </button>
                  </>
                )}

              </div>
            ) : (
              <form onSubmit={submitBooking}>
                <div className="form-label">
                  01 / SELECT YOUR EQUIPMENT
                </div>

                {equipment.map(item => (
                  <div className="booking-item" key={item.id}>
                    <div>
                      <strong>{item.name}</strong>
                      <small>
                        ₹{item.price.toLocaleString("en-IN")} / day
                      </small>
                    </div>

                    <div className="quantity-control">
                      <button
                        type="button"
                        onClick={() => updateQuantity(item.id, -1)}
                      >
                        <Minus size={13}/>
                      </button>
                      <b>{selected[item.id] || 0}</b>
                      <button
                        type="button"
                        onClick={() => updateQuantity(item.id, 1)}
                      >
                        <Plus size={13}/>
                      </button>
                    </div>
                  </div>
                ))}

                <div className="form-divider"/>

                <div className="form-label">
                  02 / TELL US ABOUT YOUR EVENT
                </div>

                <label>
                  Your name
                  <input
                    required
                    minLength={2}
                    placeholder="e.g. Alex Johnson"
                    value={booking.name}
                    onChange={e =>
                      setBooking({ ...booking, name: e.target.value })
                    }
                  />
                </label>

                <div className="form-row">
                  <label>
                    Event date
                    <input
                      required
                      type="date"
                      min={today}
                      value={booking.date}
                      onChange={e =>
                        setBooking({ ...booking, date: e.target.value })
                      }
                    />
                  </label>

                  <label>
                    Rental days
                    <select
                      value={booking.days}
                      onChange={e =>
                        setBooking({
                          ...booking,
                          days: Number(e.target.value)
                        })
                      }
                    >
                      <option value={1}>1 day</option>
                      <option value={2}>2 days</option>
                      <option value={3}>3 days</option>
                      <option value={5}>5 days</option>
                      <option value={7}>7 days</option>
                    </select>
                  </label>
                </div>

                <label>
                  Event venue
                  <input
                    required
                    minLength={2}
                    placeholder="e.g. Aditya University, Kakinada"
                    value={booking.venue}
                    onChange={e =>
                      setBooking({ ...booking, venue: e.target.value })
                    }
                  />
                </label>

                <div className="estimate">
                  <div>
                    <span>ESTIMATED TOTAL</span>
                    <small>
                      {totalItems} item(s) · {booking.days} day(s)
                    </small>
                  </div>
                  <strong>₹{total.toLocaleString("en-IN")}</strong>
                </div>

                {error && (
                  <p className="booking-error" role="alert">
                    {error}
                  </p>
                )}

                <button
                  type="submit"
                  className="submit-btn"
                  disabled={!totalItems || loading}
                >
                  {loading
                    ? "Submitting your request..."
                    : "Submit rental request"}
                  {!loading && <ArrowRight size={17}/>}
                </button>

                <p className="form-footnote">
                  Your request is subject to owner approval.
                  This is an estimate, not a confirmed booking.
                </p>
              </form>
            )}
          </div>
        </section>

        {/* AI BANNER */}
        <section className="ai-banner">
          <div className="ai-icon">
            <Sparkles size={26}/>
          </div>

          <div>
            <span className="eyebrow">
              A LITTLE HELP, WHENEVER YOU NEED IT
            </span>
            <h2>
              Meet your event planning <em>sidekick.</em>
            </h2>
            <p>
              Questions about equipment, pricing or your next event?
              EventNest AI is here to help.
            </p>
          </div>

          <button
            onClick={() => setChatOpen(true)}
            className="ai-button"
          >
            Chat with EventNest AI <ArrowUpRight size={17}/>
          </button>
        </section>
      </main>

      {/* FOOTER */}
      <footer>
        <a href="#home" className="brand footer-brand">
          <span className="brand-mark">
            <Sparkles size={21}/>
          </span>
          <span>
            eventnest<span className="brand-dot">.</span>
            <small>AI EVENT RENTALS</small>
          </span>
        </a>

        <span>Thoughtfully equipped. Beautifully celebrated.</span>
        <span>© 2026 EventNest AI</span>
      </footer>

      {/* CHAT BUTTON */}
      <button
        className="chat-fab"
        onClick={() => setChatOpen(!chatOpen)}
        aria-label="Open AI assistant"
      >
        <MessageCircle/>
        <span>Ask EventNest AI</span>
      </button>

      {/* CHAT WINDOW */}
      {chatOpen && (
        <div className="chat-window">
          <div className="chat-header">
            <div className="chat-avatar"><Bot/></div>
            <div>
              <strong>EventNest AI</strong>
              <small><span className="live-dot"/> Here to help</small>
            </div>
            <button onClick={() => setChatOpen(false)}>
              <X/>
            </button>
          </div>

          <div className="chat-messages">
            {messages.map((m, i) => (
              <div
                key={i}
                className={`chat-message ${m.from}`}
              >
                {m.text}
              </div>
            ))}
          </div>

          <form
            className="chat-input"
            onSubmit={e => {
              e.preventDefault();
              sendMessage();
            }}
          >
            <input
              value={chatInput}
              onChange={e => setChatInput(e.target.value)}
              placeholder="Ask me anything..."
            />
            <button type="submit">
              <Send size={17}/>
            </button>
          </form>
        </div>
      )}
    </div>
  );
}

export default App;
