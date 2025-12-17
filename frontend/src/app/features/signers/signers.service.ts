import { Injectable } from '@angular/core';
import { ApiService } from '../../core/api.service';
import { Observable } from 'rxjs';

export interface Signer {
  id: number;
  name: string;
  email: string;
  status: string;
  document: number;
  token?: string;
  external_id?: string;
}

export interface SignerPayload {
  name: string;
  email: string;
  document: number;
}

@Injectable({ providedIn: 'root' })
export class SignersService {
  constructor(private api: ApiService) {}

  list(): Observable<Signer[]> { 
    return this.api.get('/signers/'); 
  }
  
  create(payload: SignerPayload): Observable<Signer> { 
    return this.api.post('/signers/', payload); 
  }
  
  update(id: number, payload: Partial<SignerPayload>): Observable<Signer> { 
    return this.api.put(`/signers/${id}/`, payload); 
  }
  
  delete(id: number): Observable<any> { 
    return this.api.delete(`/signers/${id}/`); 
  }
  
  get(id: number): Observable<Signer> { 
    return this.api.get(`/signers/${id}/`); 
  }
}
