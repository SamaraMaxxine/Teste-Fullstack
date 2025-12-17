import { Injectable } from '@angular/core';
import { ApiService } from '../../core/api.service';
import { Observable } from 'rxjs';

export interface Company {
  id: number;
  name: string;
  api_token?: string;
  created_at: string;
  updated_at: string;
}

export interface CompanyPayload {
  name: string;
  api_token?: string;
}

@Injectable({ providedIn: 'root' })
export class CompaniesService {
  constructor(private api: ApiService) {}

  list(): Observable<Company[]> { 
    return this.api.get('/companies/'); 
  }
  
  create(payload: CompanyPayload): Observable<Company> { 
    return this.api.post('/companies/', payload); 
  }
  
  update(id: number, payload: Partial<CompanyPayload>): Observable<Company> { 
    return this.api.put(`/companies/${id}/`, payload); 
  }
  
  delete(id: number): Observable<any> { 
    return this.api.delete(`/companies/${id}/`); 
  }
  
  get(id: number): Observable<Company> { 
    return this.api.get(`/companies/${id}/`); 
  }
}
