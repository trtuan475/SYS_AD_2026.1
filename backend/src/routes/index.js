import { Router } from 'express';
import healthRoutes from './health.routes.js';

/**
 * API v1 router. Each module mounts its own router here, e.g.:
 *   router.use('/auth', authRoutes);         // TV1 – U1-U4
 *   router.use('/products', productRoutes);  // TV2 – U5, A1
 *   router.use('/inventory', inventoryRoutes); // TV2 – A2
 *   router.use('/cart', cartRoutes);         // TV3 – U6
 *   router.use('/orders', orderRoutes);      // TV3 – U7, U8, A3
 *   router.use('/reviews', reviewRoutes);    // TV4 – U9
 *   router.use('/promotions', promotionRoutes); // TV4 – A4
 *   router.use('/reports', reportRoutes);    // TV4 – A5
 *   router.use('/try-on', tryOnRoutes);      // TV5 – U10
 *   router.use('/recommendations', recommendationRoutes); // TV5 – U11
 */
const router = Router();
router.use('/health', healthRoutes);

export default router;
