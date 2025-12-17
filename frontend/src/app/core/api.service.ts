import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from '../../environments';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private base = environment.apiBaseUrl;

  constructor(private http: HttpClient) {}

  private headers() {
    return new HttpHeaders({ 'Content-Type': 'application/json' });
  }

  get<T>(url: string) { 
    return this.http.get<T>(`${this.base}${url}`, { headers: this.headers() }); 
  }
  
  post<T>(url: string, body: any) { 
    return this.http.post<T>(`${this.base}${url}`, body, { headers: this.headers() }); 
  }
  
  put<T>(url: string, body: any) { 
    return this.http.put<T>(`${this.base}${url}`, body, { headers: this.headers() }); 
  }
  
  delete<T>(url: string) { 
    return this.http.delete<T>(`${this.base}${url}`, { headers: this.headers() }); 
  }
}
