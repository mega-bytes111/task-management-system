import { ApplicationConfig } from '@angular/core';
import {
  provideHttpClient,
  withXsrfConfiguration
} from '@angular/common/http';
import { provideRouter, Routes } from '@angular/router';

import { AssistantComponent } from './assistant';


const routes: Routes = [
  {
    path: '',
    pathMatch: 'full',
    children: []
  },
  {
    path: 'assistant',
    component: AssistantComponent
  }
];


export const appConfig: ApplicationConfig = {
  providers: [
    provideHttpClient(
      withXsrfConfiguration({
        cookieName: 'csrftoken',
        headerName: 'X-CSRFToken'
      })
    ),
    provideRouter(routes)
  ]
};