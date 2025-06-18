import { createRouter, createWebHistory } from 'vue-router';
import LandingPage from '@/components/LandingPage.vue';
import InscriptionsPage from '@/components/InscriptionsPage.vue';
import ResultsPage from '@/components/ResultsPage.vue';

const routes = [
  {
    path: '/',
    name: 'LandingPage',
    component: LandingPage,
  },
  {
    path: '/inscriptions',
    name: 'InscriptionsPage',
    component: InscriptionsPage,
  },
  {
    path: '/results',
    name: 'ResultsPage',
    component: ResultsPage
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    // component: () => import('@/components/NotFound.vue'),
    component: LandingPage
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
