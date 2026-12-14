import { Router } from 'express';
import healthRoutes from './health.routes.js';

/**
 * API v1 router. Each module mounts its own router here, e.g.:
 *   router.use('/auth', authRoutes);         // Trần Quốc Tuấn – U1-U4
 *   router.use('/products', productRoutes);  // Trần Ngọc Tuấn – U5, A1
 *   router.use('/inventory', inventoryRoutes); // Trần Ngọc Tuấn – A2
 *   router.use('/cart', cartRoutes);         // Nguyễn Thế Châu – U6
 *   router.use('/orders', orderRoutes);      // Nguyễn Thế Châu – U7, U8, A3
 *   router.use('/reviews', reviewRoutes);    // Lê Hoàng Việt – U9
 *   router.use('/promotions', promotionRoutes); // Lê Hoàng Việt – A4
 *   router.use('/reports', reportRoutes);    // Lê Hoàng Việt – A5
 *   router.use('/try-on', tryOnRoutes);      // Phan Hoàng Quân – U10
 *   router.use('/recommendations', recommendationRoutes); // Phan Hoàng Quân – U11
 */
const router = Router();
router.use('/health', healthRoutes);

export default router;
