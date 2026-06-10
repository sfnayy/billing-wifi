import { collection, getDocs } from 'firebase/firestore';
import { db } from './config/firebaseClient.js';

async function listUsers() {
  try {
    const querySnapshot = await getDocs(collection(db, 'users'));
    querySnapshot.forEach((doc) => {
      const data = doc.data();
      console.log(`ID: ${doc.id} | Name: ${data.name} | Email: ${data.email} | Role: ${data.role}`);
    });
  } catch (error) {
    console.error("Error fetching users:", error);
  }
}

listUsers();
