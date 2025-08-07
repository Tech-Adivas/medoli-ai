import * as React from 'react';
import './App.css';

const logoUrl = process.env.PUBLIC_URL + '/logo.png';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <img src={logoUrl} alt="Tech Adivas Logo" className="App-logo" />
        <h1>Tech Adivas</h1>
        <p className="subtitle">Innovate &bull; Empower &bull; Elevate</p>
        <nav className="App-nav">
          <a href="#about">About</a>
          <a href="#services">Services</a>
          <a href="#contact">Contact</a>
        </nav>
      </header>
      <main>
        <section id="about" className="App-section">
          <h2>About Us</h2>
          <p>
            Tech Adivas is a professional software company dedicated to helping businesses innovate, empower, and elevate their digital presence. Our team delivers custom software, web, mobile, and cloud solutions tailored to your needs.
          </p>
        </section>
        <section id="services" className="App-section">
          <h2>Our Services</h2>
          <ul className="services-list">
            <li><strong>Custom Software Development</strong> – End-to-end solutions for unique business challenges.</li>
            <li><strong>Web &amp; Mobile App Development</strong> – Modern, scalable, and user-friendly applications.</li>
            <li><strong>Cloud Solutions</strong> – Migration, integration, and management for cloud infrastructure.</li>
            <li><strong>IT Consulting</strong> – Strategic advice to optimize your technology investments.</li>
            <li><strong>UI/UX Design</strong> – Beautiful, intuitive, and user-centric digital experiences.</li>
          </ul>
        </section>
        <section id="contact" className="App-section">
          <h2>Contact Us</h2>
          <p>Email: <a href="mailto:info@techadivas.com">info@techadivas.com</a></p>
          <p>Website: <a href="https://techadivas.com" target="_blank" rel="noopener noreferrer">techadivas.com</a></p>
        </section>
      </main>
      <footer className="App-footer">
        &copy; {new Date().getFullYear()} Tech Adivas. All rights reserved.
      </footer>
    </div>
  );
}

export default App; 