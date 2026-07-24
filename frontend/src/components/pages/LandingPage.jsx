import Navbar from '../layout/Navbar';
import Footer from '../layout/Footer';
import Hero from '../sections/Hero';
import DemoVideo from '../sections/DemoVideo';
import Integrations from '../sections/Integrations';
import UseCases from '../sections/UseCases';

/**
 * LandingPage — assembles all landing page sections.
 * Extracted from App.jsx so routing in App.jsx stays clean.
 */
const LandingPage = () => (
  <>
    <Navbar />
    <main id="main-content">
      <Hero />
      <DemoVideo />
      <Integrations />
      <UseCases />
    </main>
    <Footer />
  </>
);

export default LandingPage;
