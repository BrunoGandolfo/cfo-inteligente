import PropTypes from 'prop-types';

export function Card({ children, className = '' }) {
  return (
    <div className={`bg-surface border border-border rounded-xl shadow-card ${className}`}>
      {children}
    </div>
  );
}
Card.propTypes = { children: PropTypes.node, className: PropTypes.string };
export default Card;

