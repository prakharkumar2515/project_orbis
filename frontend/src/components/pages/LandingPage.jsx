import Navbar from '../layout/Navbar';
import Footer from '../layout/Footer';
import Hero from '../sections/Hero';
import Integrations from '../sections/Integrations';
import Problem from '../sections/Problem';
import Solution from '../sections/Solution';
import UseCases from '../sections/UseCases';
import CTAStrip from '../sections/CTAStrip';
import styles from './LandingPage.module.css';

/**
 * LandingPage — assembles all landing page sections for Design 3 (Glassmorphism Control Room).
 * Everything is scoped inside `styles.landingPage` so LoginPage and ConsolePage are 100% decoupled and unaffected.
 */
const LandingPage = () => (
  <div className={styles.landingPage}>
    <Navbar />
    <main id="main-content">
      <Hero />
      <Integrations />
      <Problem />
      <Solution />
      <UseCases />
      <CTAStrip />
    </main>
    <Footer />
  </div>
);

export default LandingPage;
