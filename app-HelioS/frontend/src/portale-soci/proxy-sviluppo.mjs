export default {
  '/helios.v1.PortaleSociService/**': {
    target: `http://127.0.0.1:${process.env.BACKEND_PORT || 8080}`,
  },
};
