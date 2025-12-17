import { Injectable } from '@angular/core';
import { ApiService } from '../../core/api.service';
import { Observable, throwError } from 'rxjs';
import { catchError } from 'rxjs/operators';

export interface SignerData {
  name: string;
  email: string;
}

export interface DocumentPayload {
  company: number;
  name: string;
  pdf_url?: string;
  signers?: SignerData[];
}

@Injectable({ providedIn: 'root' })
export class DocumentsService {
  constructor(private api: ApiService) {}

  list(): Observable<any> { return this.api.get('/documents/'); }
  get(id: number): Observable<any> { return this.api.get(`/documents/${id}/`); }
  create(payload: DocumentPayload): Observable<any> { 
    return this.api.post('/documents/', payload).pipe(
      catchError(error => {
        console.error('Erro detalhado na criação do documento:', error);
        return throwError(error);
      })
    );
  }
  update(id: number, payload: Partial<DocumentPayload>): Observable<any> { return this.api.put(`/documents/${id}/`, payload); }
  delete(id: number): Observable<any> { return this.api.delete(`/documents/${id}/`); }
  reanalisar(id: number): Observable<any> { return this.api.post(`/documents/${id}/reanalisar/`, {}); }
  getAnalysis(id: number): Observable<any> { return this.api.get(`/documents/${id}/analysis/`); }
  getStatus(id: number): Observable<any> { return this.api.get(`/documents/${id}/status/`); }
}
